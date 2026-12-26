#version 150

#moj_import <fog.glsl>

uniform sampler2D Sampler0;
uniform vec4 ColorModulator;
uniform float FogStart;
uniform float FogEnd;
uniform vec4 FogColor;

in vec2 paletteUV;
in vec4 lightColor;
in float vertexDistance;

out vec4 fragColor;

void main() {
    vec4 color = texture(Sampler0, paletteUV) * lightColor * ColorModulator;
    if (color.a < 0.1) discard;
    fragColor = linear_fog(color, vertexDistance, FogStart, FogEnd, FogColor);
}
