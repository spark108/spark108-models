package team.spark108.models.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.entity.RenderItem;
import net.minecraft.client.renderer.entity.RenderManager;
import net.minecraft.entity.item.EntityItem;
import net.minecraft.item.ItemStack;
import net.minecraftforge.client.IItemRenderer;
import org.lwjgl.opengl.GL11;
import team.spark108.models.StatueType;

final class StatueItemRenderer implements IItemRenderer {
    private final StatueType statue;
    private final StatueRenderer renderer;

    StatueItemRenderer(StatueType statue, StatueRenderer renderer) {
        this.statue = statue;
        this.renderer = renderer;
    }

    @Override
    public boolean handleRenderType(ItemStack stack, ItemRenderType type) {
        // Item frames also use ENTITY, but should keep the inventory sprite.
        if (type == ItemRenderType.ENTITY) return !RenderItem.renderInFrame;
        return type == ItemRenderType.EQUIPPED_FIRST_PERSON || type == ItemRenderType.EQUIPPED;
    }

    @Override
    public boolean shouldUseRenderHelper(ItemRenderType type, ItemStack stack, ItemRendererHelper helper) {
        if (!handleRenderType(stack, type)) return false;
        if (type == ItemRenderType.ENTITY) {
            // BLOCK_3D would repeat the full mesh up to five times per stack.
            return helper == ItemRendererHelper.ENTITY_ROTATION || helper == ItemRendererHelper.ENTITY_BOBBING;
        }
        return helper == ItemRendererHelper.EQUIPPED_BLOCK || helper == ItemRendererHelper.BLOCK_3D;
    }

    @Override
    public void renderItem(ItemRenderType type, ItemStack stack, Object... data) {
        if (!handleRenderType(stack, type)) return;
        boolean fancy = Minecraft.isFancyGraphicsEnabled();
        GL11.glPushMatrix();
        try {
            StatueLod lod;
            if (type == ItemRenderType.ENTITY) {
                // Forge applies a 0.5 scale and bobbing around the entity center.
                // The OBJ origin is at the feet, just above the ground at the lowest point.
                GL11.glTranslated(0, -0.15, 0);
                lod = droppedLod(fancy, data);
            } else if (type == ItemRenderType.EQUIPPED_FIRST_PERSON) {
                GL11.glTranslated(0.6, 0.75, 0.33);
                GL11.glRotatef(-66, 0, 1, 0);
                lod = StatueLod.select(fancy, 0);
            } else {
                GL11.glTranslated(0.75, 0.55, 0.65);
                GL11.glRotatef(-135, 0, 1, 0);
                lod = fancy ? StatueLod.LOD1 : StatueLod.LOD2;
            }
            double scale = (type == ItemRenderType.EQUIPPED ? 1.3 : 1.0) / statue.height;
            GL11.glScaled(scale, scale, scale);
            renderer.draw(statue, lod);
        } finally {
            GL11.glPopMatrix();
        }
    }

    private static StatueLod droppedLod(boolean fancy, Object[] data) {
        if (!fancy || data.length < 2 || !(data[1] instanceof EntityItem)) return StatueLod.LOD2;
        EntityItem item = (EntityItem) data[1];
        double distanceSq = RenderManager.instance.getDistanceToCamera(item.posX, item.posY, item.posZ);
        return distanceSq < 8 * 8 ? StatueLod.LOD1 : StatueLod.LOD2;
    }
}
