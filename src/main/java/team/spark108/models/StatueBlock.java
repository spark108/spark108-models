package team.spark108.models;

import cpw.mods.fml.relauncher.Side;
import cpw.mods.fml.relauncher.SideOnly;
import net.minecraft.block.Block;
import net.minecraft.block.material.Material;
import net.minecraft.entity.player.EntityPlayer;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.AxisAlignedBB;
import net.minecraft.world.IBlockAccess;
import net.minecraft.world.World;

import java.util.Random;

public final class StatueBlock extends Block {
    private static final int UPPER = 8;
    private static final float INSET = 0.18F;
    public final StatueType type;

    StatueBlock(StatueType type) {
        super(Material.wood);
        this.type = type;
        setBlockName(SparkModels.ID + "." + type.id);
        setBlockTextureName(SparkModels.ID + ":" + type.id);
        setStepSound(soundTypeGlass);
        setHardness(1.0F);
        setResistance(5.0F);
        setBlockBounds(INSET, 0, INSET, 1 - INSET, 1, 1 - INSET);
    }

    // Only the base needs the facing. Preserve the old two-block metadata for existing dragons.
    int metadata(int level, int facing) {
        if (level == 0) return facing;
        return type.levels == 2 ? UPPER | facing : UPPER + level - 1;
    }

    private int level(int meta) {
        if ((meta & UPPER) == 0) return 0;
        return type.levels == 2 ? 1 : meta - UPPER + 1;
    }

    @Override
    public boolean isOpaqueCube() {
        return false;
    }

    @Override
    public boolean renderAsNormalBlock() {
        return false;
    }

    @Override
    public int getRenderType() {
        return -1;
    }

    @Override
    public int getMobilityFlag() {
        return 2;
    }

    @Override
    public boolean hasTileEntity(int meta) {
        return level(meta) == 0;
    }

    @Override
    public TileEntity createTileEntity(World world, int meta) {
        return hasTileEntity(meta) ? new StatueTile() : null;
    }

    private double sectionHeight(IBlockAccess world, int x, int y, int z) {
        return Math.min(1, type.height - level(world.getBlockMetadata(x, y, z)));
    }

    @Override
    public void setBlockBoundsBasedOnState(IBlockAccess world, int x, int y, int z) {
        setBlockBounds(INSET, 0, INSET, 1 - INSET, (float) sectionHeight(world, x, y, z), 1 - INSET);
    }

    private AxisAlignedBB bounds(int x, int y, int z, double height) {
        return AxisAlignedBB.getBoundingBox(x + INSET, y, z + INSET, x + 1 - INSET, y + height, z + 1 - INSET);
    }

    @Override
    public AxisAlignedBB getCollisionBoundingBoxFromPool(World world, int x, int y, int z) {
        return bounds(x, y, z, sectionHeight(world, x, y, z));
    }

    @Override
    @SideOnly(Side.CLIENT)
    public AxisAlignedBB getSelectedBoundingBoxFromPool(World world, int x, int y, int z) {
        return bounds(x, y - level(world.getBlockMetadata(x, y, z)), z, type.height);
    }

    @Override
    public boolean canPlaceBlockAt(World world, int x, int y, int z) {
        if (y < 1 || y + type.levels > world.getHeight()
                || !World.doesBlockHaveSolidTopSurface(world, x, y - 1, z)
                || !super.canPlaceBlockAt(world, x, y, z)) return false;
        for (int i = 1; i < type.levels; i++) {
            if (!world.isAirBlock(x, y + i, z)) return false;
        }
        return world.checkNoEntityCollision(bounds(x, y, z, type.height));
    }

    @Override
    public int quantityDropped(int meta, int fortune, Random random) {
        return level(meta) == 0 ? 1 : 0;
    }

    private boolean hasBase(World world, int x, int y, int z) {
        return world.getBlock(x, y, z) == this && level(world.getBlockMetadata(x, y, z)) == 0;
    }

    private boolean isComplete(World world, int x, int y, int z) {
        if (!hasBase(world, x, y, z) || !World.doesBlockHaveSolidTopSurface(world, x, y - 1, z)) {
            return false;
        }
        int facing = world.getBlockMetadata(x, y, z);
        for (int i = 1; i < type.levels; i++) {
            if (world.getBlock(x, y + i, z) != this
                    || world.getBlockMetadata(x, y + i, z) != metadata(i, facing)) return false;
        }
        return true;
    }

    @Override
    public void onBlockHarvested(World world, int x, int y, int z, int meta, EntityPlayer player) {
        int base = y - level(meta);
        if (base != y && player.capabilities.isCreativeMode && hasBase(world, x, base, z)) {
            world.setBlockToAir(x, base, z);
        }
    }

    @Override
    public void onNeighborBlockChange(World world, int x, int y, int z, Block neighbor) {
        if (world.isRemote) return;
        int meta = world.getBlockMetadata(x, y, z);
        int base = y - level(meta);
        if (!isComplete(world, x, base, z)) {
            // Removing one section notifies its neighbors. Only the base supplies a drop.
            if (world.setBlockToAir(x, y, z) && base == y) {
                dropBlockAsItem(world, x, y, z, meta, 0);
            }
        }
    }
}
