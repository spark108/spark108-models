package team.spark108.models.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import team.spark108.models.StatueTile;

final class StatueRenderer implements BlockEntityRenderer<StatueTile> {
    private final StatueModels models;

    StatueRenderer(StatueModels models) {
        this.models = models;
    }

    @Override
    public AABB getRenderBoundingBox(StatueTile tile) {
        BlockPos base = tile.getBlockPos();
        return new AABB(base.getX() - 1, base.getY(), base.getZ() - 1,
                base.getX() + 2, base.getY() + tile.type().height, base.getZ() + 2);
    }

    @Override
    public int getViewDistance() {
        return Minecraft.useFancyGraphics() ? 64 : 32;
    }

    @Override
    public void render(StatueTile tile, float partialTick, PoseStack poses, MultiBufferSource buffers,
                       int packedLight, int packedOverlay) {
        Vec3 eye = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        double distanceSq = eye.distanceToSqr(Vec3.atCenterOf(tile.getBlockPos()));
        StatueLod lod = StatueLod.select(Minecraft.useFancyGraphics(), distanceSq);
        if (lod == null) return;

        poses.pushPose();
        try {
            poses.translate(0.5, 0, 0.5);
            poses.mulPose(Axis.YP.rotationDegrees(180 - 45 * tile.rotation()));
            models.draw(tile.type(), lod, poses, packedLight);
        } finally {
            poses.popPose();
        }
    }
}
