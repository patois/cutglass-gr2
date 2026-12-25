/* SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
 * Resident GLES2 vinyl meshes, cooperating with the SDL-owned renderer/context.
 * No audio/input ownership, per-frame buffer upload or framebuffer readback. */
#include <SDL2/SDL.h>
#include <GLES2/gl2.h>
#include <GLES2/gl2ext.h>
#include <dlfcn.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <math.h>

/* SDL still owns the context and queues every draw in order. The caller
 * passes its own entry points, allowing one interpreter crossing per group. */
typedef int (*DrawGeometry)(SDL_Renderer *,SDL_Texture *,const SDL_Vertex *,int,const int *,int);
typedef int (*DrawBlend)(SDL_Renderer *,SDL_BlendMode);
typedef int (*DrawLines)(SDL_Renderer *,const SDL_Point *,int);
/* Keep three distinct SDL polylines. Connecting the guard and the arc
 * would paint an extra chord. Return the number accepted for retry. */
int cg_guide_lines(DrawLines draw,SDL_Renderer *renderer,const SDL_Point *guard,int guard_count,
                   const SDL_Point *arc,int arc_count,int cx,int cy,int x,int y){
 const SDL_Point spoke[]={{cx,cy},{x,y},{cx,cy}};
 if(draw(renderer,guard,guard_count))return 0;
 if(draw(renderer,arc,arc_count))return 1;
 return draw(renderer,spoke,3)?2:3;
}
int cg_record_layers(DrawGeometry draw,SDL_Renderer *renderer,SDL_Texture *support,const SDL_Vertex *base,int count,
                     SDL_Texture *vinyl,SDL_Texture *light,const SDL_Vertex *layers){
 if(draw(renderer,support,base,count,NULL,0))return 0;
 if(draw(renderer,vinyl,layers,6,NULL,0))return 0;
 return draw(renderer,light,layers+6,6,NULL,0)==0;
}
int cg_colored_vertices(DrawGeometry draw,DrawBlend blend,SDL_Renderer *renderer,const SDL_Vertex *vertices,int count){
 blend(renderer,SDL_BLENDMODE_BLEND);
 int result=draw(renderer,NULL,vertices,count,NULL,0);
 blend(renderer,SDL_BLENDMODE_NONE);
 return result==0;
}
/* Submit the pending UI and the translucent layer in order. Return the
 * number accepted so fallback never repaints an already queued panel. */
int cg_ui_and_color(DrawGeometry draw,DrawBlend blend,SDL_Renderer *renderer,SDL_Texture *texture,
                    const SDL_Vertex *ui,int ui_count,const SDL_Vertex *layer,int count){
 if(draw(renderer,texture,ui,ui_count,NULL,0))return 0;
 return 1+cg_colored_vertices(draw,blend,renderer,layer,count);
}

#define GL_FUNCTIONS(X) \
 X(const GLubyte *,GetString,(GLenum)) \
 X(void,GetIntegerv,(GLenum,GLint *)) X(GLenum,GetError,(void)) \
 X(void,GetUniformfv,(GLuint,GLint,GLfloat *)) \
 X(void,GenBuffers,(GLsizei,GLuint *)) X(void,DeleteBuffers,(GLsizei,const GLuint *)) \
 X(void,BindBuffer,(GLenum,GLuint)) X(void,BufferData,(GLenum,GLsizeiptr,const void *,GLenum)) \
 X(GLuint,CreateShader,(GLenum)) X(void,ShaderSource,(GLuint,GLsizei,const GLchar *const *,const GLint *)) \
 X(void,CompileShader,(GLuint)) X(void,GetShaderiv,(GLuint,GLenum,GLint *)) \
 X(void,GetShaderInfoLog,(GLuint,GLsizei,GLsizei *,GLchar *)) X(void,DeleteShader,(GLuint)) \
 X(GLuint,CreateProgram,(void)) X(void,AttachShader,(GLuint,GLuint)) \
 X(void,BindAttribLocation,(GLuint,GLuint,const GLchar *)) X(void,LinkProgram,(GLuint)) \
 X(void,GetProgramiv,(GLuint,GLenum,GLint *)) X(void,GetProgramInfoLog,(GLuint,GLsizei,GLsizei *,GLchar *)) \
 X(void,DeleteProgram,(GLuint)) X(void,UseProgram,(GLuint)) \
 X(GLint,GetUniformLocation,(GLuint,const GLchar *)) \
 X(void,Uniform1i,(GLint,GLint)) X(void,Uniform1f,(GLint,GLfloat)) X(void,Uniform2f,(GLint,GLfloat,GLfloat)) \
 X(void,Uniform4f,(GLint,GLfloat,GLfloat,GLfloat,GLfloat)) X(void,UniformMatrix4fv,(GLint,GLsizei,GLboolean,const GLfloat *)) \
 X(void,GenTextures,(GLsizei,GLuint *)) X(void,DeleteTextures,(GLsizei,const GLuint *)) \
 X(void,ActiveTexture,(GLenum)) X(void,BindTexture,(GLenum,GLuint)) \
 X(void,TexImage2D,(GLenum,GLint,GLint,GLsizei,GLsizei,GLint,GLenum,GLenum,const void *)) \
 X(void,TexParameteri,(GLenum,GLenum,GLint)) X(void,PixelStorei,(GLenum,GLint)) \
 X(void,GenVertexArraysOES,(GLsizei,GLuint *)) X(void,DeleteVertexArraysOES,(GLsizei,const GLuint *)) \
 X(void,BindVertexArrayOES,(GLuint)) X(void,EnableVertexAttribArray,(GLuint)) \
 X(void,VertexAttribPointer,(GLuint,GLint,GLenum,GLboolean,GLsizei,const void *)) \
 X(void,DrawElements,(GLenum,GLsizei,GLenum,const void *))

typedef struct {
#define DECLARE(ret,name,args) ret (*name)args;
 GL_FUNCTIONS(DECLARE)
#undef DECLARE
} Api;
typedef struct {
 GLint program,vao,array,active,texture1,unpack;
} Saved;
typedef struct {GLuint vao,vbo,normal;int ready;} Mesh;
typedef struct {
 Api gl;
 int (*flush)(SDL_Renderer *);
 int (*geometry)(SDL_Renderer *,SDL_Texture *,const SDL_Vertex *,int,const int *,int);
 int (*bind_texture)(SDL_Texture *,float *,float *);
 int (*query_texture)(SDL_Texture *,Uint32 *,int *,int *,int *);
 SDL_Texture *(*get_target)(SDL_Renderer *);
 void *(*get_proc)(const char *);
 SDL_Renderer *renderer;SDL_Texture *texture;GLuint atlas,program,index[2];
 GLint projection,camera,rotation,radius,tile,relief,art,normal,swap;
 Mesh meshes[6];char error[512];unsigned uploads,draws;
} Vinyl;
static void save(Vinyl *v,Saved *s){
 Api *g=&v->gl;
 g->GetIntegerv(GL_CURRENT_PROGRAM,&s->program);g->GetIntegerv(GL_VERTEX_ARRAY_BINDING_OES,&s->vao);
 g->GetIntegerv(GL_ARRAY_BUFFER_BINDING,&s->array);g->GetIntegerv(GL_ACTIVE_TEXTURE,&s->active);
 g->ActiveTexture(GL_TEXTURE1);g->GetIntegerv(GL_TEXTURE_BINDING_2D,&s->texture1);
 g->GetIntegerv(GL_UNPACK_ALIGNMENT,&s->unpack);
}
static void restore(Vinyl *v,const Saved *s){
 Api *g=&v->gl;g->BindVertexArrayOES((GLuint)s->vao);g->BindBuffer(GL_ARRAY_BUFFER,(GLuint)s->array);
 g->ActiveTexture(GL_TEXTURE1);g->BindTexture(GL_TEXTURE_2D,(GLuint)s->texture1);
 g->PixelStorei(GL_UNPACK_ALIGNMENT,s->unpack);g->ActiveTexture((GLenum)s->active);g->UseProgram((GLuint)s->program);
}
static GLuint shader(Vinyl *v,GLenum type,const char *source){
 Api *g=&v->gl;GLuint id=g->CreateShader(type);if(!id)return 0;
 g->ShaderSource(id,1,&source,NULL);g->CompileShader(id);GLint ok=0;g->GetShaderiv(id,GL_COMPILE_STATUS,&ok);
 if(!ok){g->GetShaderInfoLog(id,sizeof(v->error),NULL,v->error);g->DeleteShader(id);return 0;}
 return id;
}
void cg_gpu_close(Vinyl *v){
 if(!v)return;
 Api *g=&v->gl;
 if(g->DeleteProgram && v->program)g->DeleteProgram(v->program);
 if(g->DeleteBuffers)g->DeleteBuffers(2,v->index);
 for(int i=0;i<6;i++){
  if(g->DeleteBuffers)g->DeleteBuffers(1,&v->meshes[i].vbo);
  if(g->DeleteTextures)g->DeleteTextures(1,&v->meshes[i].normal);
  if(g->DeleteVertexArraysOES)g->DeleteVertexArraysOES(1,&v->meshes[i].vao);
 }
 free(v);
}
Vinyl *cg_gpu_open(void *sdl,SDL_Renderer *renderer,SDL_Texture *texture,const char *vertex,const char *fragment,char *error,int maximum){
 Vinyl *v=calloc(1,sizeof(*v));if(!v)return NULL;
 v->renderer=renderer;v->texture=texture;
#define SDL_LOAD(field,name) do{*(void **)(&v->field)=dlsym(sdl,name);if(!v->field){snprintf(v->error,sizeof(v->error),"Missing %s",name);goto failed;}}while(0)
 SDL_LOAD(flush,"SDL_RenderFlush");SDL_LOAD(geometry,"SDL_RenderGeometry");
 SDL_LOAD(get_target,"SDL_GetRenderTarget");SDL_LOAD(bind_texture,"SDL_GL_BindTexture");SDL_LOAD(query_texture,"SDL_QueryTexture");SDL_LOAD(get_proc,"SDL_GL_GetProcAddress");
#undef SDL_LOAD
#define LOAD(ret,name,args) do{v->gl.name=(ret (*)args)v->get_proc("gl" #name);if(!v->gl.name){snprintf(v->error,sizeof(v->error),"Missing gl%s",#name);goto failed;}}while(0);
 GL_FUNCTIONS(LOAD)
#undef LOAD
 if(v->flush(renderer)){snprintf(v->error,sizeof(v->error),"Cannot flush SDL renderer");goto failed;}
 const char *extensions=(const char *)v->gl.GetString(GL_EXTENSIONS);
 GLint units=0;v->gl.GetIntegerv(GL_MAX_VERTEX_TEXTURE_IMAGE_UNITS,&units);
 if(!extensions || !strstr(extensions,"GL_OES_texture_float") || !strstr(extensions,"GL_OES_vertex_array_object") || units<1){snprintf(v->error,sizeof(v->error),"Resident vinyl requires float vertex textures and VAOs");goto failed;}
 Uint32 format=0;
 if(v->query_texture(texture,&format,NULL,NULL,NULL) || format!=SDL_PIXELFORMAT_ARGB8888 || SDL_BYTEORDER!=SDL_LIL_ENDIAN){snprintf(v->error,sizeof(v->error),"Unsupported atlas pixel format");goto failed;}
 /* SDL updates its own bound-texture cache here. Leave unit zero matching it. */
 v->gl.ActiveTexture(GL_TEXTURE0);
 if(v->bind_texture(texture,NULL,NULL)){snprintf(v->error,sizeof(v->error),"Cannot bind SDL atlas");goto failed;}
 GLint atlas=0;v->gl.GetIntegerv(GL_TEXTURE_BINDING_2D,&atlas);v->atlas=(GLuint)atlas;
 Saved state;save(v,&state);
 GLuint vs=shader(v,GL_VERTEX_SHADER,vertex),fs=shader(v,GL_FRAGMENT_SHADER,fragment);
 if(!vs || !fs){if(vs)v->gl.DeleteShader(vs);if(fs)v->gl.DeleteShader(fs);restore(v,&state);goto failed;}
 v->program=v->gl.CreateProgram();v->gl.AttachShader(v->program,vs);v->gl.AttachShader(v->program,fs);
 const char *attributes[]={"a_world","a_light","a_scene","a_gl"};
 for(int i=0;i<4;i++)v->gl.BindAttribLocation(v->program,(GLuint)i,attributes[i]);
 v->gl.LinkProgram(v->program);v->gl.DeleteShader(vs);v->gl.DeleteShader(fs);
 GLint ok=0;v->gl.GetProgramiv(v->program,GL_LINK_STATUS,&ok);
 if(!ok){v->gl.GetProgramInfoLog(v->program,sizeof(v->error),NULL,v->error);restore(v,&state);goto failed;}
#define UNIFORM(field,name) v->field=v->gl.GetUniformLocation(v->program,name)
 UNIFORM(projection,"u_projection");UNIFORM(camera,"u_camera");UNIFORM(rotation,"u_rotation");
 UNIFORM(radius,"u_radius");UNIFORM(tile,"u_tile");UNIFORM(relief,"u_relief");UNIFORM(art,"u_art");UNIFORM(normal,"u_normal");UNIFORM(swap,"u_swap");
#undef UNIFORM
 /* Element buffers belong to our VAOs; never change SDL's element binding. */
 GLuint temporary=0;v->gl.GenVertexArraysOES(1,&temporary);v->gl.BindVertexArrayOES(temporary);
 v->gl.GenBuffers(2,v->index);
 for(int full=0;full<2;full++){
  GLushort data[9216];int count=0;
  for(int ring=0;ring<24;){int step=full || ring>=20?1:4;
   for(int sector=0;sector<64;sector++){
    const int corners[6]={ring*65+sector,(ring+step)*65+sector,(ring+step)*65+sector+1,ring*65+sector,(ring+step)*65+sector+1,ring*65+sector+1};
    for(int j=0;j<6;j++)data[count++]=(GLushort)corners[j];
   }ring+=step;
  }
  v->gl.BindBuffer(GL_ELEMENT_ARRAY_BUFFER,v->index[full]);v->gl.BufferData(GL_ELEMENT_ARRAY_BUFFER,count*sizeof(*data),data,GL_STATIC_DRAW);
 }
 restore(v,&state);v->gl.DeleteVertexArraysOES(1,&temporary);
 if(v->gl.GetError()!=GL_NO_ERROR){snprintf(v->error,sizeof(v->error),"Cannot prepare resident GPU indices");goto failed;}
 return v;
failed:
 if(error && maximum>0)snprintf(error,(size_t)maximum,"%s",v->error[0]?v->error:"GPU initialization failed");
 cg_gpu_close(v);return NULL;
}
int cg_gpu_upload(Vinyl *v,int slot,const float *vertices,int count,const float *normals){
 if(!v || slot<0 || slot>=6 || !vertices || count!=1625)return 0;
 Api *g=&v->gl;Mesh *m=&v->meshes[slot];Saved state;save(v,&state);
 if(!m->vao)g->GenVertexArraysOES(1,&m->vao);
 if(!m->vbo)g->GenBuffers(1,&m->vbo);
 if(!m->normal)g->GenTextures(1,&m->normal);
 g->BindVertexArrayOES(m->vao);g->BindBuffer(GL_ARRAY_BUFFER,m->vbo);
 g->BufferData(GL_ARRAY_BUFFER,(GLsizeiptr)count*10*sizeof(float),vertices,GL_STATIC_DRAW);
 const int sizes[]={2,3,4,1},offsets[]={0,2,5,9};
 for(int i=0;i<4;i++){g->EnableVertexAttribArray((GLuint)i);g->VertexAttribPointer((GLuint)i,sizes[i],GL_FLOAT,GL_FALSE,40,(const void *)(size_t)(offsets[i]*4));}
 g->BindTexture(GL_TEXTURE_2D,m->normal);g->PixelStorei(GL_UNPACK_ALIGNMENT,4);
 const float flat[]={0,0,0};
 g->TexImage2D(GL_TEXTURE_2D,0,GL_RGB,normals?256:1,normals?256:1,0,GL_RGB,GL_FLOAT,normals?normals:flat);
 g->TexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_NEAREST);g->TexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MAG_FILTER,GL_NEAREST);
 g->TexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_S,GL_CLAMP_TO_EDGE);g->TexParameteri(GL_TEXTURE_2D,GL_TEXTURE_WRAP_T,GL_CLAMP_TO_EDGE);
 GLenum error=g->GetError();restore(v,&state);if(error!=GL_NO_ERROR){snprintf(v->error,sizeof(v->error),"GPU upload error %u",error);return 0;}
 m->ready=1;v->uploads++;return 1;
}
int cg_gpu_draw(Vinyl *v,int slot,double cx,double cy,double sx,double sy,double radius,double angle,int tile_x,int tile_y,int black,int full,int relief){
 if(!v || slot<0 || slot>=6 || !v->meshes[slot].ready || !isfinite(cx+cy+sx+sy+radius+angle) || sx<=0 || sy<=0 || radius<=0 || (full!=0 && full!=1))return 0;
 /* A zero-area SDL triangle applies its queued target, clip, blend and
  * projection state without changing a pixel. Flush once before raw GLES. */
 SDL_Vertex point[3];memset(point,0,sizeof(point));
 for(int i=0;i<3;i++)point[i].color=(SDL_Color){255,255,255,255};
 if(v->geometry(v->renderer,v->texture,point,3,NULL,0) || v->flush(v->renderer))return 0;
 Saved state;save(v,&state);Api *g=&v->gl;
 GLint location=g->GetUniformLocation((GLuint)state.program,"u_projection");
 if(location<0){restore(v,&state);snprintf(v->error,sizeof(v->error),"Missing SDL projection");return 0;}
 GLfloat projection[16];g->GetUniformfv((GLuint)state.program,location,projection);
 g->UseProgram(v->program);g->UniformMatrix4fv(v->projection,1,GL_FALSE,projection);
 g->Uniform4f(v->camera,(float)cx,(float)cy,(float)sx,(float)sy);
 g->Uniform2f(v->rotation,(float)cos(angle),(float)sin(angle));g->Uniform1f(v->radius,(float)radius);
 g->Uniform4f(v->tile,(float)tile_x,(float)tile_y,(float)black,0);g->Uniform1i(v->relief,relief);
 SDL_Texture *target=v->get_target(v->renderer);Uint32 format=0;
 if(target)v->query_texture(target,&format,NULL,NULL,NULL);
 g->Uniform1i(v->swap,target && (format==SDL_PIXELFORMAT_ARGB8888 || format==SDL_PIXELFORMAT_RGB888));
 g->Uniform1i(v->art,0);g->Uniform1i(v->normal,1);
 g->BindTexture(GL_TEXTURE_2D,v->meshes[slot].normal);
 g->BindVertexArrayOES(v->meshes[slot].vao);g->BindBuffer(GL_ELEMENT_ARRAY_BUFFER,v->index[full]);
 g->DrawElements(GL_TRIANGLES,full?9216:3456,GL_UNSIGNED_SHORT,NULL);
 GLenum error=g->GetError();restore(v,&state);
 if(error!=GL_NO_ERROR){snprintf(v->error,sizeof(v->error),"GPU draw error %u",error);return 0;}
 v->draws++;return 1;
}
const char *cg_gpu_error(Vinyl *v){return v?v->error:"No GPU renderer";}
unsigned cg_gpu_uploads(Vinyl *v){return v?v->uploads:0;}
unsigned cg_gpu_draws(Vinyl *v){return v?v->draws:0;}
/* Native diagnostic reduction; never used by the normal drawing path. */
void cg_gpu_compare(const unsigned char *a,const unsigned char *b,int pixels,unsigned long long *out){
 if(!a || !b || !out || pixels<0)return;
 for(int j=0;j<4;j++)out[j]=0;
 for(int i=0;i<pixels;i++){
  unsigned maximum=0;
  for(int j=0;j<3;j++){int d=(int)a[i*4+j]-(int)b[i*4+j];unsigned value=(unsigned)(d<0?-d:d);out[2]+=value;if(value>maximum)maximum=value;}
  out[0]+=maximum>0;out[1]+=maximum>2;if(maximum>out[3])out[3]=maximum;
 }
}
