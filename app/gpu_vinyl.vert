// SPDX-License-Identifier: MIT
// GPU translation of the retained source-material response, sampled at the
// original mesh corners before the same triangle interpolation.
precision highp float;
attribute vec2 a_world;
attribute vec3 a_light;
attribute vec4 a_scene;
attribute float a_gl;
uniform mat4 u_projection;
uniform vec4 u_camera;
uniform vec2 u_rotation;
uniform float u_radius;
uniform vec4 u_tile;
uniform bool u_relief;
uniform sampler2D u_normal;
varying highp vec2 v_uv;
varying mediump vec4 v_color;
vec3 shape_at(vec2 material){
    vec2 p=clamp((material/2.16+0.5)*256.0-0.5,0.0,255.0);
    vec2 first=floor(p),next=min(first+1.0,255.0),f=p-first;
    vec3 a=texture2D(u_normal,(first+0.5)/256.0).rgb;
    vec3 b=texture2D(u_normal,(vec2(next.x,first.y)+0.5)/256.0).rgb;
    vec3 c=texture2D(u_normal,(vec2(first.x,next.y)+0.5)/256.0).rgb;
    vec3 d=texture2D(u_normal,(next+0.5)/256.0).rgb;
    return (a*(1.0-f.x)+b*f.x)*(1.0-f.y)+(c*(1.0-f.x)+d*f.x)*f.y;
}
void main(){
    float co=u_rotation.x,si=u_rotation.y;
    vec2 xy=a_world/u_radius;
    vec2 material=vec2(xy.x*co+xy.y*si,-xy.x*si+xy.y*co);
    float old_u=((u_tile.z>0.5?2.5:1.5)+material.x/2.08)/3.0;
    float old_v=0.5+material.y/2.08;
    v_uv=vec2((u_tile.x+(old_u*3.0-(u_tile.z>0.5?2.0:1.0))*352.0)/4096.0,
              (u_tile.y+old_v*352.0)/4096.0);
    vec3 color=a_light;
    if(u_relief){
        vec3 shape=shape_at(material);
        if(any(notEqual(shape,vec3(0.0)))){
            vec2 slope=vec2(co*shape.y-si*shape.z,si*shape.y+co*shape.z);
            vec3 normal=normalize(vec3(-slope,1.0));
            vec3 light=normalize(vec3(a_scene.xy,2200.0-shape.x));
            vec3 half_v=normalize(light+vec3(0.0,0.0,1.0));
            float nl=dot(normal,light),nv=normal.z,nh=dot(normal,half_v);
            float alpha2=0.0484;
            float denominator=nh*nh*(alpha2-1.0)+1.0;
            float gl=2.0*nl/(nl+sqrt(alpha2+(1.0-alpha2)*nl*nl));
            float gv=2.0*nv/(nv+sqrt(alpha2+(1.0-alpha2)*nv*nv));
            float specular=a_scene.w/(denominator*denominator)*gl*gv/(a_gl*nv);
            float response=0.35*nl/a_scene.z+0.65*specular;
            color=floor(clamp(color*response,0.0,255.0)+0.5);
        }
    }
    v_color=vec4(color/255.0,1.0);
    gl_Position=u_projection*vec4(u_camera.xy+a_world*u_camera.zw,0.0,1.0);
}
