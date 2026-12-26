package team.spark108.models.client;

import com.mojang.blaze3d.vertex.PoseStack;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.client.model.BakedModelWrapper;

import java.util.List;

final class StatueItemModel extends BakedModelWrapper<BakedModel> {
    private final ItemOverrides overrides = new ItemOverrides() {
        @Override
        public BakedModel resolve(BakedModel model, ItemStack stack, ClientLevel world, LivingEntity holder, int seed) {
            if (stack.getCount() > 1 && stack.getEntityRepresentation() instanceof ItemEntity) {
                return new DroppedStack(model);
            }
            return model;
        }
    };

    StatueItemModel(BakedModel sprite) {
        super(sprite);
    }

    @Override
    public ItemOverrides getOverrides() {
        return overrides;
    }

    @Override
    public boolean isCustomRenderer() {
        return true;
    }

    @Override
    public BakedModel applyTransform(ItemDisplayContext context, PoseStack poses, boolean leftHand) {
        BakedModel sprite = super.applyTransform(context, poses, leftHand);
        return StatueLod.usesMesh(context) ? this : sprite;
    }

    // ItemEntityRenderer resolves the model once, then requests up to five copies of it.
    // Scope the flag to that one render call so separate entities never suppress one another.
    static final class DroppedStack extends BakedModelWrapper<BakedModel> {
        private boolean rendered;

        DroppedStack(BakedModel model) {
            super(model);
        }

        @Override
        public boolean isGui3d() {
            return true; // Keep the first copy centered, without a stack of flat sprite offsets.
        }

        @Override
        public BakedModel applyTransform(ItemDisplayContext context, PoseStack poses, boolean leftHand) {
            if (context == ItemDisplayContext.GROUND) {
                if (rendered) return this;
                rendered = true;
            }
            return super.applyTransform(context, poses, leftHand);
        }

        @Override
        public boolean isCustomRenderer() {
            return false;
        }

        @Override
        public List<BakedModel> getRenderPasses(ItemStack stack, boolean fabulous) {
            return List.of();
        }
    }
}
