import java.net.URL;
import java.util.ResourceBundle;

import javafx.fxml.FXML;
import javafx.fxml.Initializable;
import javafx.scene.control.Button;
import javafx.scene.control.TextField;

public class StartController implements Initializable {

    @FXML private TextField portField;
    @FXML private Button startServerButton;
    @FXML private Button stopServerButton;
    @FXML private Button goToBoardButton;

    private CardGameServer app;
    private BoardController boardController;

    public void setApp(CardGameServer app) {
        this.app = app;
    }

    public void setBoardController(BoardController boardController) {
        this.boardController = boardController;
    }

    @Override
    public void initialize(URL location, ResourceBundle resources) {
        stopServerButton.setDisable(true);
        goToBoardButton.setDisable(true);

        startServerButton.setOnAction(e -> {
            int port;
            try {
                port = Integer.parseInt(portField.getText());
            } catch (NumberFormatException ex) {
                return;
            }
            boardController.startServer(port);
            stopServerButton.setDisable(false);
            goToBoardButton.setDisable(false);
        });

        stopServerButton.setOnAction(e -> {
            boardController.stopServer();
            goToBoardButton.setDisable(true);
        });

        goToBoardButton.setOnAction(e -> app.showServerScene());
    }
}
