package team.spark108.models;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;

public final class StatueTile extends BlockEntity {
    public StatueTile(BlockPos pos, BlockState state) {
        super(SparkModels.STATUE_TILE.get(), pos, state);
    }

    public StatueType type() {
        return ((StatueBlock) getBlockState().getBlock()).type;
    }

    public int rotation() {
        return getBlockState().getValue(StatueBlock.ROTATION);
    }
}
