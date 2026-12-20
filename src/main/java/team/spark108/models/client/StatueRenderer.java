package team.spark108.models.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.GLAllocation;
import net.minecraft.client.renderer.OpenGlHelper;
import net.minecraft.client.renderer.tileentity.TileEntitySpecialRenderer;
import net.minecraft.client.resources.IResourceManager;
import net.minecraft.client.resources.IResourceManagerReloadListener;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.ResourceLocation;
import net.minecraftforge.client.model.obj.GroupObject;
import net.minecraftforge.client.model.obj.WavefrontObject;
import org.lwjgl.opengl.GL11;
import team.spark108.models.SparkModels;
import team.spark108.models.StatueBlock;
import team.spark108.models.StatueType;

import java.util.EnumMap;

public final class StatueRenderer extends TileEntitySpecialRenderer implements IResourceManagerReloadListener {
    private static final int LIGHT_LAYERS = 3;
    private final EnumMap<StatueType, Integer> displayLists = new EnumMap<>(StatueType.class);
    private final EnumMap<StatueType, ResourceLocation> textures = new EnumMap<>(StatueType.class);

    @Override
    public void onResourceManagerReload(IResourceManager manager) {
        for (StatueType type : StatueType.values()) {
            String path = "models/" + type.id;
            Integer previous = displayLists.put(type, compileLevels(path));
            if (previous != null) GLAllocation.deleteDisplayLists(previous);
            textures.put(type, new ResourceLocation(SparkModels.ID, path + ".png"));
        }
    }

    private int compileLevels(String path) {
        StatueLod[] levels = StatueLod.values();
        int base = GLAllocation.generateDisplayLists(levels.length * LIGHT_LAYERS);
        try {
            for (StatueLod lod : levels) {
                ResourceLocation file = new ResourceLocation(SparkModels.ID, path + lod.suffix + ".obj");
                compile(new WavefrontObject(file), base + lod.ordinal() * LIGHT_LAYERS);
            }
            return base;
        } catch (RuntimeException | Error failure) {
            GLAllocation.deleteDisplayLists(base);
            throw failure;
        }
    }

    private void compile(WavefrontObject model, int lists) {
        // The body, softly lit details and bright accents each use a different lightmap value.
        for (int pass = 0; pass < LIGHT_LAYERS; pass++) {
            GL11.glNewList(lists + pass, GL11.GL_COMPILE);
            try {
                for (GroupObject group : model.groupObjects) {
                    int layer = group.name.startsWith("ice_") ? 2 : group.name.startsWith("frost_") ? 1 : 0;
                    if (layer == pass) group.render();
                }
            } finally {
                GL11.glEndList();
            }
        }
    }

    @Override
    public void renderTileEntityAt(TileEntity tile, double x, double y, double z, float partialTicks) {
        // The dispatcher supplies camera-relative coordinates of the base block's corner.
        double dx = x + 0.5;
        double dy = y + 0.5;
        double dz = z + 0.5;
        StatueLod lod = StatueLod.select(Minecraft.isFancyGraphicsEnabled(), dx * dx + dy * dy + dz * dz);
        if (lod == null) return;

        StatueType type = ((StatueBlock) tile.getBlockType()).type;
        GL11.glPushMatrix();
        try {
            GL11.glTranslated(dx, y, dz);
            GL11.glRotatef(180 - 45 * (tile.getBlockMetadata() & 7), 0, 1, 0);
            draw(type, lod);
        } finally {
            GL11.glPopMatrix();
        }
    }

    void draw(StatueType type, StatueLod lod) {
        int lists = displayLists.get(type) + lod.ordinal() * LIGHT_LAYERS;
        float blockLight = OpenGlHelper.lastBrightnessX;
        float skyLight = OpenGlHelper.lastBrightnessY;
        GL11.glPushAttrib(GL11.GL_ENABLE_BIT | GL11.GL_CURRENT_BIT | GL11.GL_TEXTURE_BIT);
        try {
            // Facet lighting is baked into the palette. Keep the world's lightmap on the body.
            GL11.glDisable(GL11.GL_LIGHTING);
            GL11.glColor4f(1, 1, 1, 1);
            Minecraft.getMinecraft().getTextureManager().bindTexture(textures.get(type));
            GL11.glCallList(lists);
            OpenGlHelper.setLightmapTextureCoords(OpenGlHelper.lightmapTexUnit, Math.max(128, blockLight), skyLight);
            GL11.glCallList(lists + 1);
            OpenGlHelper.setLightmapTextureCoords(OpenGlHelper.lightmapTexUnit, 240, 240);
            GL11.glCallList(lists + 2);
        } finally {
            OpenGlHelper.setLightmapTextureCoords(OpenGlHelper.lightmapTexUnit, blockLight, skyLight);
            GL11.glPopAttrib();
        }
    }
}
