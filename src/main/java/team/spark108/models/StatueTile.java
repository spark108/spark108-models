package team.spark108.models;

import cpw.mods.fml.relauncher.Side;
import cpw.mods.fml.relauncher.SideOnly;
import net.minecraft.tileentity.TileEntity;
import net.minecraft.util.AxisAlignedBB;

public final class StatueTile extends TileEntity {
    @Override
    public boolean canUpdate() {
        return false;
    }

    @Override
    @SideOnly(Side.CLIENT)
    public AxisAlignedBB getRenderBoundingBox() {
        // Include wings, hair and ornaments at diagonal rotations.
        StatueType type = ((StatueBlock) getBlockType()).type;
        return AxisAlignedBB.getBoundingBox(xCoord - 0.25, yCoord, zCoord - 0.25,
                xCoord + 1.25, yCoord + type.height, zCoord + 1.25);
    }
}
