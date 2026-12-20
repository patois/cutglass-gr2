// SPDX-License-Identifier: MIT
precision mediump float;
uniform sampler2D u_art;
uniform bool u_swap;
varying highp vec2 v_uv;
varying mediump vec4 v_color;
void main(){
    // SDL's little-endian ARGB8888 atlas is uploaded in BGRA byte order.
    vec4 color=texture2D(u_art,v_uv).bgra*v_color;
    gl_FragColor=u_swap?color.bgra:color;
}
