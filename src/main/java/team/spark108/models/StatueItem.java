package team.spark108.models;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;

public final class StatueItem extends BlockItem {
    public StatueItem(StatueBlock block) {
        super(block, new Properties());
    }

    public StatueType type() {
        return ((StatueBlock) getBlock()).type;
    }

    @Override
    protected boolean canPlace(BlockPlaceContext context, BlockState state) {
        Level level = context.getLevel();
        BlockPos base = context.getClickedPos();
        Player player = context.getPlayer();
        if (level.isOutsideBuildHeight(base.above(type().levels - 1))
                || !StatueBlock.hasSupport(level, base) || !super.canPlace(context, state)) {
            return false;
        }
        for (int i = 1; i < type().levels; i++) {
            BlockPos pos = base.above(i);
            if (!level.isEmptyBlock(pos) || !level.isUnobstructed(state.setValue(StatueBlock.PART, i), pos,
                    net.minecraft.world.phys.shapes.CollisionContext.empty())) {
                return false;
            }
            if (player != null && (!level.mayInteract(player, pos)
                    || !player.mayUseItemAt(pos, context.getClickedFace(), context.getItemInHand()))) {
                return false;
            }
        }
        return true;
    }

    @Override
    protected boolean placeBlock(BlockPlaceContext context, BlockState state) {
        Level level = context.getLevel();
        BlockPos base = context.getClickedPos();
        int flags = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;
        // The base can replace grass or snow. Install it last so a failed placement leaves that block intact.
        for (int i = type().levels - 1; i >= 0; i--) {
            boolean placed = i == 0 ? super.placeBlock(context, state)
                    : level.setBlock(base.above(i), state.setValue(StatueBlock.PART, i), flags);
            if (!placed) {
                for (int j = i + 1; j < type().levels; j++) {
                    level.setBlock(base.above(j), Blocks.AIR.defaultBlockState(), flags);
                }
                return false;
            }
        }
        for (int i = 1; i < type().levels; i++) {
            level.updateNeighborsAt(base.above(i), getBlock());
        }
        return true;
    }
}
