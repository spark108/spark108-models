package team.spark108.models.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.BlockEntityWithoutLevelRenderer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import team.spark108.models.StatueItem;
import team.spark108.models.StatueType;

final class StatueItemRenderer extends BlockEntityWithoutLevelRenderer {
    private final StatueModels models;

    StatueItemRenderer(Minecraft game, StatueModels models) {
        super(game.getBlockEntityRenderDispatcher(), game.getEntityModels());
        this.models = models;
    }

    @Override
    public void renderByItem(ItemStack stack, ItemDisplayContext context, PoseStack poses, MultiBufferSource buffers,
                             int packedLight, int packedOverlay) {
        if (!(stack.getItem() instanceof StatueItem item) || !StatueLod.usesMesh(context)) return;

        double distanceSq = Double.POSITIVE_INFINITY;
        if (context == ItemDisplayContext.GROUND && stack.getEntityRepresentation() instanceof ItemEntity entity) {
            distanceSq = entity.distanceToSqr(Minecraft.getInstance().gameRenderer.getMainCamera().getPosition());
        }
        StatueLod lod = StatueLod.forItem(context, Minecraft.useFancyGraphics(), distanceSq);
        StatueType type = item.type();
        poses.pushPose();
        try {
            transform(poses, context, type.height);
            models.draw(type, lod, poses, packedLight);
        } finally {
            poses.popPose();
        }
    }

    static void transform(PoseStack poses, ItemDisplayContext context, double height) {
        boolean left = context == ItemDisplayContext.FIRST_PERSON_LEFT_HAND
                || context == ItemDisplayContext.THIRD_PERSON_LEFT_HAND;
        double scale = 1.0 / height;
        if (context == ItemDisplayContext.GROUND) {
            // The ground transform halves the size, vanilla supplies spin and bobbing.
            poses.translate(0.5, 0.35, 0.5);
        } else if (context.firstPerson()) {
            poses.translate(left ? 0.4 : 0.6, 0.75, 0.33);
            poses.mulPose(Axis.YP.rotationDegrees(left ? 66 : -66));
        } else {
            poses.translate(left ? 0.25 : 0.75, 0.55, 0.65);
            poses.mulPose(Axis.YP.rotationDegrees(left ? 135 : -135));
            scale *= 1.3;
        }
        poses.scale((float) scale, (float) scale, (float) scale);
    }
}
