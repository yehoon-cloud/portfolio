import javafx.application.Application;
import javafx.fxml.FXMLLoader;
import javafx.scene.Parent;
import javafx.scene.Scene;
import javafx.stage.Stage;

public class CardGameClient extends Application {

    private Stage primaryStage;
    private Scene gameScene;
    private Scene resultScene;
    private ResultController resultController;

    public static void main(String[] args) {
        launch(args);
    }

    @Override
    public void start(Stage primaryStage) throws Exception {
        this.primaryStage = primaryStage;

        FXMLLoader welcomeLoader = new FXMLLoader(getClass().getResource("/FXML/welcome.fxml"));
        Parent welcomeRoot = welcomeLoader.load();
        WelcomeController welcomeController = welcomeLoader.getController();
        welcomeController.setMain(this);
        Scene welcomeScene = new Scene(welcomeRoot, 500, 400);
        welcomeScene.getStylesheets().add("/Style/style.css");

        FXMLLoader gameLoader = new FXMLLoader(getClass().getResource("/FXML/game.fxml"));
        Parent gameRoot = gameLoader.load();
        GameController gameController = gameLoader.getController();
        gameController.setMain(this);
        gameScene = new Scene(gameRoot, 700, 500);
        gameScene.getStylesheets().add("/Style/style.css");

        FXMLLoader resultLoader = new FXMLLoader(getClass().getResource("/FXML/result.fxml"));
        Parent resultRoot = resultLoader.load();
        resultController = resultLoader.getController();
        resultController.setMain(this);
        resultScene = new Scene(resultRoot, 400, 250);

        welcomeController.setGameController(gameController);

        primaryStage.setTitle("3 Card Poker Game");
        primaryStage.setScene(welcomeScene);
        primaryStage.show();
    }

    public void showGameScene() {
        primaryStage.setScene(gameScene);
    }

    public void showResultScene(boolean won, int amount) {
        resultController.setResult(won, amount);
        primaryStage.setScene(resultScene);
    }
}
