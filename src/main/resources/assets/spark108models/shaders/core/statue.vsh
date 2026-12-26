#version 150

#moj_import <fog.glsl>

in vec3 Position;
in vec2 UV0;
in ivec2 UV2;

uniform sampler2D Sampler2;
uniform mat4 ModelViewMat;
uniform mat4 ProjMat;
uniform ivec2 WorldLight;
uniform int FogShape;

out vec2 paletteUV;
out vec4 lightColor;
out float vertexDistance;

void main() {
    vec4 view = ModelViewMat * vec4(Position, 1.0);
    gl_Position = ProjMat * view;
    vertexDistance = fog_distance(view.xyz, FogShape);
    paletteUV = UV0;
    lightColor = texelFetch(Sampler2, max(WorldLight, UV2 / 16), 0);
}
