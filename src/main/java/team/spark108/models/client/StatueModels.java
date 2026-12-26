package team.spark108.models.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.ByteBufferBuilder;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.blaze3d.vertex.VertexFormatElement;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimplePreparableReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;
import net.neoforged.neoforge.client.GlStateBackup;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;
import team.spark108.models.SparkModels;
import team.spark108.models.StatueType;

import java.io.BufferedReader;
import java.io.IOException;
import java.io.UncheckedIOException;
import java.util.HashMap;
import java.util.Map;

final class StatueModels extends SimplePreparableReloadListener<Map<StatueModels.Key, StatueMesh>> {
    static final VertexFormat FORMAT = VertexFormat.builder()
            .add("Position", VertexFormatElement.POSITION)
            .add("UV0", VertexFormatElement.UV0)
            .add("UV2", VertexFormatElement.UV2)
            .build();

    record Key(StatueType type, StatueLod lod) {}

    private record Model(VertexBuffer buffer, ResourceLocation palette) {}

    private Map<Key, Model> models = Map.of();
    private ShaderInstance shader;

    void setShader(ShaderInstance shader) {
        this.shader = shader;
    }

    @Override
    protected Map<Key, StatueMesh> prepare(ResourceManager manager, ProfilerFiller profiler) {
        Map<Key, StatueMesh> meshes = new HashMap<>();
        for (StatueType type : StatueType.values()) {
            for (StatueLod lod : StatueLod.values()) {
                ResourceLocation file = resource("models/" + type.id + lod.suffix + ".obj");
                try (BufferedReader reader = manager.openAsReader(file)) {
                    meshes.put(new Key(type, lod), StatueMesh.read(reader));
                } catch (IOException e) {
                    throw new UncheckedIOException("Cannot load " + file, e);
                }
            }
        }
        return meshes;
    }

    @Override
    protected void apply(Map<Key, StatueMesh> meshes, ResourceManager manager, ProfilerFiller profiler) {
        Map<Key, Model> replacement = new HashMap<>();
        try {
            meshes.forEach((key, mesh) -> {
                ResourceLocation palette = resource("models/" + key.type.id + ".png");
                VertexBuffer buffer = new VertexBuffer(VertexBuffer.Usage.STATIC);
                replacement.put(key, new Model(buffer, palette));
                upload(buffer, mesh.vertices);
            });
        } catch (RuntimeException | Error failure) {
            replacement.values().forEach(model -> model.buffer.close());
            throw failure;
        } finally {
            VertexBuffer.unbind();
        }
        clear();
        models = replacement;
    }

    private static void upload(VertexBuffer buffer, float[] vertices) {
        int bytes = vertices.length / StatueMesh.STRIDE * FORMAT.getVertexSize();
        try (ByteBufferBuilder memory = new ByteBufferBuilder(bytes)) {
            BufferBuilder builder = new BufferBuilder(memory, VertexFormat.Mode.TRIANGLES, FORMAT);
            for (int i = 0; i < vertices.length; i += StatueMesh.STRIDE) {
                int minimum = (int) vertices[i + 5];
                builder.addVertex(vertices[i], vertices[i + 1], vertices[i + 2])
                        .setUv(vertices[i + 3], vertices[i + 4])
                        .setLight(LightTexture.pack(minimum, minimum == 15 ? 15 : 0));
            }
            buffer.bind();
            buffer.upload(builder.buildOrThrow());
        }
    }

    void clear() {
        models.values().forEach(model -> model.buffer.close());
        models = Map.of();
    }

    void draw(StatueType type, StatueLod lod, PoseStack poses, int packedLight) {
        Model model = models.get(new Key(type, lod));
        if (model == null || shader == null) return;

        int previousTexture = RenderSystem.getShaderTexture(0);
        int previousLightmap = RenderSystem.getShaderTexture(2);
        GlStateBackup previousState = new GlStateBackup();
        RenderSystem.backupGlState(previousState);
        try {
            // Direct VBO draws bypass RenderType, which may have just disabled depth testing.
            RenderSystem.enableDepthTest();
            RenderSystem.depthFunc(GL11.GL_LEQUAL);
            RenderSystem.depthMask(true);
            RenderSystem.disableBlend();
            RenderSystem.setShaderTexture(0, model.palette);
            Minecraft.getInstance().gameRenderer.lightTexture().turnOnLightLayer();
            shader.safeGetUniform("WorldLight").set(LightTexture.block(packedLight), LightTexture.sky(packedLight));
            Matrix4f view = new Matrix4f(RenderSystem.getModelViewMatrix()).mul(poses.last().pose());
            model.buffer.bind();
            model.buffer.drawWithShader(view, RenderSystem.getProjectionMatrix(), shader);
        } finally {
            VertexBuffer.unbind();
            RenderSystem.setShaderTexture(0, previousTexture);
            RenderSystem.setShaderTexture(2, previousLightmap);
            RenderSystem.restoreGlState(previousState);
        }
    }

    static ResourceLocation resource(String path) {
        return ResourceLocation.fromNamespaceAndPath(SparkModels.ID, path);
    }
}
