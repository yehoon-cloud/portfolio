import java.io.Serializable;
import java.util.ArrayList;

public class PokerInfo implements Serializable {

    private ArrayList<Card> dealerHand;      // sorted, used for hand evaluation
    private ArrayList<Card> playerHand;      // sorted, used for hand evaluation
    private ArrayList<Card> dealerHandGUI;   // shuffled, used for display
    private ArrayList<Card> playerHandGUI;   // shuffled, used for display

    private int anteBet;
    private int pairPlusBet;
    private int playBet;
    private int numPlay;

    private int pairPlusWinnings;
    private int gameWinnings;
    private int totalWinnings;
    private String command;

    public void addToTotal(int winnings) {
        totalWinnings += winnings;
    }

    public void incrementNumPlay() {
        numPlay++;
    }

    public void setPlayerHand(ArrayList<Card> hand) { playerHand = hand; }
    public ArrayList<Card> getPlayerHand() { return playerHand; }

    public void setDealerHand(ArrayList<Card> hand) { dealerHand = hand; }
    public ArrayList<Card> getDealerHand() { return dealerHand; }

    public void setPlayerHandGUI(ArrayList<Card> hand) { playerHandGUI = hand; }
    public ArrayList<Card> getPlayerHandGUI() { return playerHandGUI; }

    public void setDealerHandGUI(ArrayList<Card> hand) { dealerHandGUI = hand; }
    public ArrayList<Card> getDealerHandGUI() { return dealerHandGUI; }

    public void setAnteBet(int bet) { anteBet = bet; }
    public int getAnteBet() { return anteBet; }

    public void setPairPlus(int bet) { pairPlusBet = bet; }
    public int getPairPlus() { return pairPlusBet; }

    public void setPlayBet(int bet) { playBet = bet; }
    public int getPlayBet() { return playBet; }

    public void setNumPlay(int n) { numPlay = n; }
    public int getNumPlay() { return numPlay; }

    public void setPairPlusWinnings(int winnings) { pairPlusWinnings = winnings; }
    public int getPairPlusWinnings() { return pairPlusWinnings; }

    public void setGameWinnings(int winnings) { gameWinnings = winnings; }
    public int getGameWinnings() { return gameWinnings; }

    public void setTotalWinnings(int winnings) { totalWinnings = winnings; }
    public int getTotalWinnings() { return totalWinnings; }

    public void setCommand(String command) { this.command = command; }
    public String getCommand() { return command; }
}
