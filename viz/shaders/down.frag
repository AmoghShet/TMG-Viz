in vec2 vUv;
out vec4 o;
uniform sampler2D uSrc;
uniform vec2 uTexel;
void main(){
  vec2 d = 0.5*uTexel;
  o = 0.25*(texture(uSrc, vUv+vec2(-d.x,-d.y)) + texture(uSrc, vUv+vec2(d.x,-d.y))
          + texture(uSrc, vUv+vec2(-d.x, d.y)) + texture(uSrc, vUv+vec2(d.x, d.y)));
}
