import java.net.URL;
import java.util.ArrayList;
import java.util.ResourceBundle;

import javafx.animation.PauseTransition;
import javafx.application.Platform;
import javafx.fxml.FXML;
import javafx.fxml.Initializable;
import javafx.scene.Scene;
import javafx.scene.control.Button;
import javafx.scene.control.MenuItem;
import javafx.scene.control.TextArea;
import javafx.scene.control.TextField;
import javafx.util.Duration;

public class GameController implements Initializable {

    private static final int START_BUDGET = 1000;
    private static final int MIN_BET = 5;
    private static final int MAX_BET = 25;
    private static final String DARK_CSS = "/Style/darkmode.css";

    private static final String RULES =
            "*** BASIC 3-CARD POKER RULES ***\n\n" +
            "1. Bets:\n" +
            "   - Ante: $5–$25\n" +
            "   - Pair Plus: Optional, $5–$25\n\n" +
            "2. Deal:\n" +
            "   You get 3 cards, dealer gets 3.\n\n" +
            "3. Your Move:\n" +
            "   - PLAY: Bet equal to Ante\n" +
            "   - FOLD: Forfeit Ante + PP\n\n" +
            "4. Dealer:\n" +
            "   Must have Q-high or better to qualify.\n\n" +
            "5. If dealer doesn’t qualify:\n" +
            "   - Ante: pays 1:1\n" +
            "   - Play: pushes\n\n" +
            "6. Pair Plus Payouts:\n" +
            "   - Pair: 1:1\n" +
            "   - Flush: 3:1\n" +
            "   - Straight: 6:1\n" +
            "   - Three-of-a-Kind: 30:1\n" +
            "   - Straight Flush: 40:1\n";

    @FXML private MenuItem exitMenu;
    @FXML private MenuItem freshStartMenu;
    @FXML private MenuItem newLookMenu;
    @FXML private Button dealButton;
    @FXML private Button playButton;
    @FXML private Button foldButton;
    @FXML private TextField ppBetField;
    @FXML private TextField anteBetField;
    @FXML private TextArea clientStatus;
    @FXML private TextArea instructionArea;
    @FXML private TextArea infoArea;
    @FXML private TextArea dealerHandField;
    @FXML private TextArea playerHandField;

    private CardGameClient main;
    private ClientNetwork net;
    private PokerInfo info;
    private boolean darkMode = false;

    public void setMain(CardGameClient main) {
        this.main = main;
    }

    public void setClientNetwork(ClientNetwork net) {
        this.net = net;
    }

    @Override
    public void initialize(URL url, ResourceBundle rb) {
        exitMenu.setOnAction(e -> Platform.exit());
        freshStartMenu.setOnAction(e -> freshStart());
        newLookMenu.setOnAction(e -> toggleTheme());

        playButton.setDisable(true);
        foldButton.setDisable(true);

        info = new PokerInfo();
        info.setTotalWinnings(START_BUDGET);
        updateStatusDisplay();
        instructionArea.setText(RULES);

        dealButton.setOnAction(e -> deal());
        playButton.setOnAction(e -> play());
        foldButton.setOnAction(e -> fold());
    }

    private void deal() {
        infoArea.setText("Dealer plays with Queen high or better");
        dealerHandField.clear();
        playerHandField.clear();

        int ante = parseBet(anteBetField.getText());
        int pp = ppBetField.getText().isEmpty() ? 0 : parseBet(ppBetField.getText());
        boolean validAnte = ante >= MIN_BET && ante <= MAX_BET;
        boolean validPP = pp == 0 || (pp >= MIN_BET && pp <= MAX_BET);

        if (!validAnte || !validPP) {
            infoArea.setText((validAnte ? "" : "Ante bet between $5 and $25\n")
                    + (validPP ? "" : "Pair Plus bet between $5 and $25"));
            return;
        }

        info.setAnteBet(ante);
        info.setPairPlus(pp);
        info.setCommand("deal");
        net.send(info);

        playButton.setDisable(false);
        foldButton.setDisable(false);
        dealButton.setDisable(true);
        anteBetField.setDisable(true);
        ppBetField.setDisable(true);
    }

    /** Returns -1 for input that is not a whole number, which fails the range check. */
    private static int parseBet(String text) {
        try {
            return Integer.parseInt(text.trim());
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    private void play() {
        dealButton.setDisable(false);
        playButton.setDisable(true);
        foldButton.setDisable(true);
        anteBetField.setDisable(false);
        ppBetField.setDisable(false);

        info.setPlayBet(info.getAnteBet());
        info.setCommand("play");
        net.send(info);
    }

    private void fold() {
        dealButton.setDisable(false);
        playButton.setDisable(true);
        foldButton.setDisable(true);
        anteBetField.setDisable(false);
        ppBetField.setDisable(false);
        playerHandField.clear();
        dealerHandField.clear();

        info.setCommand("fold");
        net.send(info);
    }

    private void freshStart() {
        info = new PokerInfo();
        info.setTotalWinnings(START_BUDGET);
        info.setCommand("freshStart");

        anteBetField.clear();
        ppBetField.clear();
        playerHandField.clear();
        dealerHandField.clear();
        infoArea.clear();

        dealButton.setDisable(false);
        playButton.setDisable(true);
        foldButton.setDisable(true);
        anteBetField.setDisable(false);
        ppBetField.setDisable(false);

        updateStatusDisplay();
        net.send(info);
    }

    public void update(PokerInfo info) {
        this.info = info;
        updateStatusDisplay();
        playerHandField.setText(cardsText(info.getPlayerHandGUI()));

        String command = info.getCommand();
        if (command.equals("play") || command.equals("fold")) {
            dealerHandField.setText(cardsText(info.getDealerHandGUI()));
        }
        if (command.equals("deal")) {
            infoArea.setText("Cards dealt. Choose Play or Fold");
        }
        if (command.equals("play")) {
            showPlayResult(info);
            showResultAfterDelay(info);
        }
        if (command.equals("fold")) {
            int ppWinnings = info.getPairPlusWinnings();
            infoArea.setText("You folded.\n" + (ppWinnings > 0
                    ? "Pair-Plus wins: " + ppWinnings
                    : "No Pair-Plus win."));
            showResultAfterDelay(info);
        }
    }

    private void showPlayResult(PokerInfo result) {
        if (!ThreeCardLogic.isDealerReady(result.getDealerHand())) {
            infoArea.setText("Dealer does not have at least Queen high\nAnte pays 1:1. Play pushes.");
            return;
        }
        int round = result.getGameWinnings() + result.getPairPlusWinnings();
        if (round > 0) {
            infoArea.setText("You beat the dealer!\nWon: " + round);
        } else if (round < 0) {
            infoArea.setText("You lost to the dealer.\nLost: " + (-round));
        } else {
            infoArea.setText("Push. Bets returned.");
        }
    }

    private void showResultAfterDelay(PokerInfo result) {
        PauseTransition pause = new PauseTransition(Duration.seconds(2));
        pause.setOnFinished(e -> {
            int roundWinnings = result.getGameWinnings() + result.getPairPlusWinnings();
            main.showResultScene(roundWinnings > 0, roundWinnings);
        });
        pause.play();
    }

    private void updateStatusDisplay() {
        clientStatus.setText(
                "ANTE Bet: " + info.getAnteBet() +
                "\nPAIR PLUS Bet: " + info.getPairPlus() +
                "\nPLAY Bet: " + info.getPlayBet() +
                "\n--------------------------" +
                "\nGame Winnings: " + info.getGameWinnings() +
                "\nPair Plus Winnings: " + info.getPairPlusWinnings() +
                "\n--------------------------" +
                "\nTOTAL Winnings: " + info.getTotalWinnings());
    }

    private static String cardsText(ArrayList<Card> cards) {
        StringBuilder sb = new StringBuilder();
        for (Card c : cards) {
            sb.append(c).append("\n");
        }
        return sb.toString();
    }

    private void toggleTheme() {
        Scene scene = clientStatus.getScene();
        if (scene == null) return;

        if (darkMode) {
            scene.getStylesheets().remove(DARK_CSS);
        } else {
            scene.getStylesheets().add(DARK_CSS);
        }
        darkMode = !darkMode;
    }

    public void serverDisconnected() {
        infoArea.setText("Disconnected from server.");
        dealButton.setDisable(true);
        playButton.setDisable(true);
        foldButton.setDisable(true);
    }
}
