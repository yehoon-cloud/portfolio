import java.util.ArrayList;

public class Deck {

    private final ArrayList<Card> cards = new ArrayList<>(52);

    public Deck() {
        for (char suit : "SHCD".toCharArray()) {
            for (int rank = 1; rank <= 13; rank++) {
                cards.add(new Card(suit, rank));
            }
        }
    }

    /** Draws 3 random cards, sorted by rank. */
    public ArrayList<Card> draw() {
        ArrayList<Card> hand = new ArrayList<>(3);
        for (int i = 0; i < 3; i++) {
            hand.add(cards.remove((int) (Math.random() * cards.size())));
        }
        hand.sort((a, b) -> Integer.compare(a.getRank(), b.getRank()));
        return hand;
    }
}
