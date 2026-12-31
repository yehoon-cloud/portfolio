import javafx.application.Application;
import javafx.fxml.FXMLLoader;
import javafx.scene.Parent;
import javafx.scene.Scene;
import javafx.stage.Stage;

public class CardGameServer extends Application {

    private Stage primaryStage;
    private Scene boardScene;

    public static void main(String[] args) {
        launch(args);
    }

    @Override
    public void start(Stage primaryStage) throws Exception {
        this.primaryStage = primaryStage;

        FXMLLoader startLoader = new FXMLLoader(getClass().getResource("/FXML/start.fxml"));
        Parent startRoot = startLoader.load();
        StartController startController = startLoader.getController();
        startController.setApp(this);
        Scene startScene = new Scene(startRoot, 450, 250);
        startScene.getStylesheets().add("/Style/style.css");

        FXMLLoader boardLoader = new FXMLLoader(getClass().getResource("/FXML/board.fxml"));
        Parent boardRoot = boardLoader.load();
        BoardController boardController = boardLoader.getController();
        boardScene = new Scene(boardRoot, 600, 400);
        boardScene.getStylesheets().add("/Style/style.css");

        startController.setBoardController(boardController);

        primaryStage.setTitle("3 Card Poker Game Server");
        primaryStage.setScene(startScene);
        primaryStage.show();
    }

    public void showServerScene() {
        primaryStage.setScene(boardScene);
    }
}
