package team.spark108.models;

import net.minecraft.block.Block;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.init.Blocks;
import net.minecraft.item.ItemBlock;
import net.minecraft.item.ItemStack;
import net.minecraft.util.MathHelper;
import net.minecraft.world.World;

public final class StatueItem extends ItemBlock {
    public StatueItem(Block block) {
        super(block);
    }

    @Override
    public boolean placeBlockAt(ItemStack stack, EntityPlayer player, World world, int x, int y, int z,
                                int side, float hitX, float hitY, float hitZ, int metadata) {
        StatueBlock block = (StatueBlock) field_150939_a;
        if (!block.canPlaceBlockAt(world, x, y, z)) return false;
        int levels = block.type.levels;
        for (int i = 0; i < levels; i++) {
            if (!player.canPlayerEdit(x, y + i, z, side, stack)) return false;
        }

        int facing = MathHelper.floor_double(player.rotationYaw / 45.0 + 0.5) & 7;
        // Set the empty upper cells first. The base may replace snow or grass, so commit it last.
        for (int i = levels - 1; i >= 0; i--) {
            if (!world.setBlock(x, y + i, z, block, block.metadata(i, facing), 2)) {
                for (int j = i + 1; j < levels; j++) {
                    world.setBlock(x, y + j, z, Blocks.air, 0, 2);
                }
                return false;
            }
        }
        for (int i = 0; i < levels; i++) {
            world.notifyBlocksOfNeighborChange(x, y + i, z, block);
        }
        return true;
    }
}
