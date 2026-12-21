package team.spark108.models;

public enum StatueType {
    FROST_DRAGON("frost_dragon", 1.80),
    VIOLET_BLOSSOM("violet_blossom", 2.16),
    KANNA("kanna", 1.44),
    TOHRU("tohru", 1.80),
    TOHRU_SMILE("tohru_smile", 1.80);

    public final String id;
    public final double height;
    final int levels;

    StatueType(String id, double height) {
        this.id = id;
        this.height = height;
        this.levels = (int) Math.ceil(height);
    }
}
