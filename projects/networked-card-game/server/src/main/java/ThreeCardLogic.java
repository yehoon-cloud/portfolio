import java.util.ArrayList;

public class ThreeCardLogic {

    private static boolean isStraight(ArrayList<Card> c) {
        int r1 = c.get(0).getRank();
        int r2 = c.get(1).getRank();
        int r3 = c.get(2).getRank();

        boolean normal = r1 + 1 == r2 && r2 + 1 == r3;
        boolean aceLow = r1 == 1 && r2 == 2 && r3 == 3;
        boolean aceHigh = r1 == 12 && r2 == 13 && r3 == 1;
        return normal || aceLow || aceHigh;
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

    public static boolean isDealerReady(ArrayList<Card> dealerHand) {
        int highRank = dealerHand.get(2).getRank();
        return highRank >= 12 || highRank == 1;
    }

    private static int convertAceHigh(int rank) {
        return rank == 1 ? 14 : rank;
    }

    /** Returns 1 if the player wins, -1 if the dealer wins. */
    public static int compare(ArrayList<Card> playerHand, ArrayList<Card> dealerHand) {
        int playerRank = evalHand(playerHand);
        int dealerRank = evalHand(dealerHand);

        if (playerRank < dealerRank) return 1;
        if (playerRank > dealerRank) return -1;

        int pHigh = convertAceHigh(playerHand.get(2).getRank());
        int dHigh = convertAceHigh(dealerHand.get(2).getRank());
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
        if (rank == 3) return 5 * pairPlusBet;
        if (rank == 4) return 4 * pairPlusBet;
        if (rank == 5) return pairPlusBet;
        return -pairPlusBet;
    }

    public static int calculateWinnings(ArrayList<Card> playerHand, ArrayList<Card> dealerHand, int anteBet, int pairPlusBet, int playBet) {
        return evalGameWinning(playerHand, dealerHand, anteBet, playBet) + evalPPWinning(playerHand, pairPlusBet);
    }
}
