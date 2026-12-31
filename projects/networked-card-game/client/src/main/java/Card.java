import java.io.Serializable;
import java.util.Set;

public class Card implements Serializable {

    private static final Set<Character> SUITS = Set.of('H', 'C', 'D', 'S');

    private final int rank;
    private final char suit;

    public Card(char suit, int rank) {
        if (!SUITS.contains(suit)) throw new IllegalArgumentException("Invalid suit: " + suit);
        if (rank < 1 || rank > 13) throw new IllegalArgumentException("Invalid rank: " + rank);
        this.suit = suit;
        this.rank = rank;
    }

    public int getRank() {
        return rank;
    }

    public char getSuit() {
        return suit;
    }

    @Override
    public String toString() {
        return rank + "" + suit;
    }
}
