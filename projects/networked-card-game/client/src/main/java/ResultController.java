import java.net.URL;
import java.util.ResourceBundle;

import javafx.fxml.FXML;
import javafx.fxml.Initializable;
import javafx.scene.control.Button;
import javafx.scene.control.Label;

public class ResultController implements Initializable {

    @FXML private Label resultLabel;
    @FXML private Label amountLabel;
    @FXML private Button playAgainButton;
    @FXML private Button exitButton;

    private CardGameClient main;

    public void setMain(CardGameClient main) {
        this.main = main;
    }

    public void setResult(boolean won, int amount) {
        resultLabel.setText(won ? "You Won!" : "You Lost!");
        amountLabel.setText("This round: " + amount);
    }

    @Override
    public void initialize(URL location, ResourceBundle resources) {
        playAgainButton.setOnAction(e -> main.showGameScene());
        exitButton.setOnAction(e -> System.exit(0));
    }
}
