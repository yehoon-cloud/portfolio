import java.net.URL;
import java.util.ResourceBundle;

import javafx.fxml.FXML;
import javafx.fxml.Initializable;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.control.TextField;

public class WelcomeController implements Initializable {

    @FXML private Label welcome;
    @FXML private TextField portField;
    @FXML private TextField ipField;
    @FXML private Button startButton;

    private CardGameClient main;
    private GameController gameController;

    public void setMain(CardGameClient main) {
        this.main = main;
    }

    public void setGameController(GameController gameController) {
        this.gameController = gameController;
    }

    @Override
    public void initialize(URL location, ResourceBundle resources) {
        startButton.setOnAction(e -> connect());
    }

    private void connect() {
        int port;
        try {
            port = Integer.parseInt(portField.getText());
        } catch (NumberFormatException ex) {
            welcome.setText("Port must be a whole number.");
            return;
        }

        String ip = ipField.getText();
        ClientNetwork net = new ClientNetwork(port, ip);
        if (!net.connect()) {
            welcome.setText("Cannot connect to server at " + ip + ":" + port);
            return;
        }

        gameController.setClientNetwork(net);
        net.setGameController(gameController);
        new Thread(net).start();
        main.showGameScene();
    }
}
