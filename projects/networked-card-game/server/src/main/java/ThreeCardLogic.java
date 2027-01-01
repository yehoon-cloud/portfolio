import java.util.ArrayList;
import java.util.Arrays;

public class ThreeCardLogic {

    private static int aceHigh(int rank) {
        return rank == 1 ? 14 : rank;
    }

    /** Order-independent: hands are sorted by rank with the Ace low, so Q-K-A is checked as 12-13-14. */
    private static boolean isStraight(ArrayList<Card> c) {
        int[] r = {aceHigh(c.get(0).getRank()), aceHigh(c.get(1).getRank()), aceHigh(c.get(2).getRank())};
        Arrays.sort(r);

        boolean normal = r[1] == r[0] + 1 && r[2] == r[1] + 1;
        boolean aceLow = r[0] == 2 && r[1] == 3 && r[2] == 14;
        return normal || aceLow;
    }

    /** Returns 1 (straight flush) through 6 (high card). Lower is better. */
    public static int evalHand(ArrayList<Card> hand) {
        Card c1 = hand.get(0), c2 = hand.get(1), c3 = hand.get(2);
        boolean straight = isStraight(hand);
        boolean flush = c1.getSuit() == c2.getSuit() && c2.getSuit() == c3.getSuit();
        boolean threeOfKind = c1.getRank() == c2.getRank() && c2.getRank() == c3.getRank();
        boolean pair = c1.getRank() == c2.getRank() || c2.getRank() == c3.getRank() || c1.getRank() == c3.getRank();

        if (straight && flush) return 1;
        if (threeOfKind) return 2;
        if (straight) return 3;
        if (flush) return 4;
        if (pair) return 5;
        return 6;
    }

    private static int highCard(ArrayList<Card> hand) {
        int high = 0;
        for (Card c : hand) {
            high = Math.max(high, aceHigh(c.getRank()));
        }
        return high;
    }

    /** The dealer qualifies with a Queen or better (Ace counts as high). */
    public static boolean isDealerReady(ArrayList<Card> dealerHand) {
        return highCard(dealerHand) >= 12;
    }

    /** Returns 1 if the player wins, -1 if the dealer wins, 0 on a push (same hand value and high card). */
    public static int compare(ArrayList<Card> playerHand, ArrayList<Card> dealerHand) {
        int playerRank = evalHand(playerHand);
        int dealerRank = evalHand(dealerHand);

        if (playerRank < dealerRank) return 1;
        if (playerRank > dealerRank) return -1;

        int pHigh = highCard(playerHand);
        int dHigh = highCard(dealerHand);
        if (pHigh == dHigh) return 0;
        return pHigh > dHigh ? 1 : -1;
    }

    public static int evalGameWinning(ArrayList<Card> playerHand, ArrayList<Card> dealerHand, int anteBet, int playBet) {
        if (!isDealerReady(dealerHand)) return anteBet;

        int cmp = compare(playerHand, dealerHand);
        if (cmp > 0) return anteBet + playBet;
        if (cmp < 0) return -(anteBet + playBet);
        return 0;
    }

    public static int evalPPWinning(ArrayList<Card> playerHand, int pairPlusBet) {
        if (pairPlusBet == 0) return 0;

        int rank = evalHand(playerHand);
        if (rank == 1) return 40 * pairPlusBet;
        if (rank == 2) return 30 * pairPlusBet;
        if (rank == 3) return 6 * pairPlusBet;
        if (rank == 4) return 3 * pairPlusBet;
        if (rank == 5) return pairPlusBet;
        return -pairPlusBet;
    }

    public static int calculateWinnings(ArrayList<Card> playerHand, ArrayList<Card> dealerHand, int anteBet, int pairPlusBet, int playBet) {
        return evalGameWinning(playerHand, dealerHand, anteBet, playBet) + evalPPWinning(playerHand, pairPlusBet);
    }
}
