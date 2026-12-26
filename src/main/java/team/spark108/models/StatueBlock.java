package team.spark108.models;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

public final class StatueBlock extends Block implements EntityBlock {
    static final IntegerProperty PART = IntegerProperty.create("part", 0, 2);
    static final IntegerProperty ROTATION = IntegerProperty.create("rotation", 0, 7);
    private static final double INSET = 0.18;
    public final StatueType type;
    private final VoxelShape[] outlines = new VoxelShape[3];
    private final VoxelShape[] collisions = new VoxelShape[3];

    StatueBlock(StatueType type) {
        super(Properties.of().mapColor(MapColor.WOOD).strength(1.0F, 5.0F).sound(SoundType.GLASS)
                .pushReaction(PushReaction.BLOCK).noOcclusion().dynamicShape());
        this.type = type;
        registerDefaultState(stateDefinition.any().setValue(PART, 0).setValue(ROTATION, 0));
        for (int i = 0; i < outlines.length; i++) {
            outlines[i] = Shapes.box(INSET, -i, INSET, 1 - INSET, type.height - i, 1 - INSET);
            collisions[i] = i >= type.levels ? Shapes.empty() : Shapes.box(
                    INSET, 0, INSET, 1 - INSET, Math.min(1, type.height - i), 1 - INSET);
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
        builder.add(PART, ROTATION);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext context) {
        int rotation = Mth.floor(context.getRotation() / 45.0F + 0.5F) & 7;
        return defaultBlockState().setValue(ROTATION, rotation);
    }

    @Override
    public StatueTile newBlockEntity(BlockPos pos, BlockState state) {
        return state.getValue(PART) == 0 ? new StatueTile(pos, state) : null;
    }

    @Override
    protected RenderShape getRenderShape(BlockState state) {
        return RenderShape.INVISIBLE;
    }

    @Override
    protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return outlines[state.getValue(PART)];
    }

    @Override
    protected VoxelShape getCollisionShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext context) {
        return collisions[state.getValue(PART)];
    }

    static boolean hasSupport(Level level, BlockPos base) {
        BlockPos floor = base.below();
        return level.getBlockState(floor).isFaceSturdy(level, floor, Direction.UP);
    }

    private boolean complete(Level level, BlockPos base, BlockState state) {
        if (state.getValue(PART) >= type.levels || !hasSupport(level, base)) {
            return false;
        }
        for (int i = 0; i < type.levels; i++) {
            if (level.getBlockState(base.above(i)) != state.setValue(PART, i)) {
                return false;
            }
        }
        return true;
    }

    @Override
    public BlockState playerWillDestroy(Level level, BlockPos pos, BlockState state, Player player) {
        int part = state.getValue(PART);
        if (!level.isClientSide && part > 0 && player.isCreative()) {
            BlockPos base = pos.below(part);
            if (level.getBlockState(base) == state.setValue(PART, 0)) {
                level.destroyBlock(base, false);
            }
        }
        return super.playerWillDestroy(level, pos, state, player);
    }

    @Override
    protected void neighborChanged(BlockState state, Level level, BlockPos pos,
                                   Block neighbor, BlockPos neighborPos, boolean movedByPiston) {
        if (!level.isClientSide && level.getBlockState(pos) == state
                && !complete(level, pos.below(state.getValue(PART)), state)) {
            level.destroyBlock(pos, state.getValue(PART) == 0);
        }
    }
}
