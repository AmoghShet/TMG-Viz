in vec4 vCol;
in float vMatter;                    // 1 for matter (smoke, fibres), 0 for light that is not matter (V4's beam and horizon)
layout(location = 0) out vec4 o;
layout(location = 1) out vec4 oMatter;
void main(){ o = vCol; oMatter = vec4(vMatter, 0.0, 0.0, 0.0); }
