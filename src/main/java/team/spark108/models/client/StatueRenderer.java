package team.spark108.models.client;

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
    private final EnumMap<StatueType, Integer> displayLists = new EnumMap<>(StatueType.class);
    private final EnumMap<StatueType, ResourceLocation> textures = new EnumMap<>(StatueType.class);

    @Override
    public void onResourceManagerReload(IResourceManager manager) {
        for (StatueType type : StatueType.values()) {
            String path = "models/" + type.id;
            WavefrontObject model = new WavefrontObject(new ResourceLocation(SparkModels.ID, path + ".obj"));
            Integer previous = displayLists.put(type, compile(model));
            if (previous != null) GLAllocation.deleteDisplayLists(previous);
            textures.put(type, new ResourceLocation(SparkModels.ID, path + ".png"));
        }
    }

    private int compile(WavefrontObject model) {
        int lists = GLAllocation.generateDisplayLists(3);
        // The body, softly lit details and bright accents each use a different lightmap value.
        for (int pass = 0; pass < 3; pass++) {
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
        return lists;
    }

    @Override
    public void renderTileEntityAt(TileEntity tile, double x, double y, double z, float partialTicks) {
        StatueType type = ((StatueBlock) tile.getBlockType()).type;
        int lists = displayLists.get(type);
        float blockLight = OpenGlHelper.lastBrightnessX;
        float skyLight = OpenGlHelper.lastBrightnessY;
        GL11.glPushMatrix();
        GL11.glPushAttrib(GL11.GL_ENABLE_BIT | GL11.GL_CURRENT_BIT | GL11.GL_TEXTURE_BIT);
        try {
            GL11.glTranslated(x + 0.5, y, z + 0.5);
            GL11.glRotatef(180 - 45 * (tile.getBlockMetadata() & 7), 0, 1, 0);
            // Facet lighting is baked into the palette. Keep the world's lightmap on the body.
            GL11.glDisable(GL11.GL_LIGHTING);
            GL11.glColor4f(1, 1, 1, 1);
            bindTexture(textures.get(type));
            GL11.glCallList(lists);
            OpenGlHelper.setLightmapTextureCoords(OpenGlHelper.lightmapTexUnit, Math.max(128, blockLight), skyLight);
            GL11.glCallList(lists + 1);
            OpenGlHelper.setLightmapTextureCoords(OpenGlHelper.lightmapTexUnit, 240, 240);
            GL11.glCallList(lists + 2);
        } finally {
            OpenGlHelper.setLightmapTextureCoords(OpenGlHelper.lightmapTexUnit, blockLight, skyLight);
            GL11.glPopAttrib();
            GL11.glPopMatrix();
        }
    }
}
