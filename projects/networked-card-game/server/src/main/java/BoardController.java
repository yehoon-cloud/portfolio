import java.net.URL;
import java.util.ResourceBundle;

import javafx.application.Platform;
import javafx.collections.FXCollections;
import javafx.collections.ObservableList;
import javafx.fxml.FXML;
import javafx.fxml.Initializable;
import javafx.scene.control.Button;
import javafx.scene.control.Label;
import javafx.scene.control.ListView;
import javafx.scene.control.TableColumn;
import javafx.scene.control.TableView;
import javafx.scene.control.cell.PropertyValueFactory;

public class BoardController implements Initializable {

    @FXML private ListView<String> logArea;
    @FXML private TableView<ServerMessage> clientsTableView;
    @FXML private TableColumn<ServerMessage, Integer> clientColumn;
    @FXML private TableColumn<ServerMessage, Integer> numPlayColumn;
    @FXML private TableColumn<ServerMessage, Integer> betColumn;
    @FXML private TableColumn<ServerMessage, Integer> earnedColumn;
    @FXML private TableColumn<ServerMessage, Integer> totalColumn;
    @FXML private Button stopButton;
    @FXML private Label portLabel;

    private final ObservableList<String> clientStatusList = FXCollections.observableArrayList();
    private final ObservableList<ServerMessage> clientTableData = FXCollections.observableArrayList();
    private TheServer theServer;

    @Override
    public void initialize(URL location, ResourceBundle resources) {
        stopButton.setOnAction(e -> stopServer());

        for (int i = 1; i <= TheServer.MAX_CLIENTS; i++) {
            clientStatusList.add("Client " + i + ": Not joined yet");
        }
        logArea.setItems(clientStatusList);

        clientColumn.setCellValueFactory(new PropertyValueFactory<>("clientId"));
        numPlayColumn.setCellValueFactory(new PropertyValueFactory<>("numPlay"));
        betColumn.setCellValueFactory(new PropertyValueFactory<>("totalBet"));
        earnedColumn.setCellValueFactory(new PropertyValueFactory<>("gameWinnings"));
        totalColumn.setCellValueFactory(new PropertyValueFactory<>("totalWinnings"));
        clientsTableView.setItems(clientTableData);
    }

    public void startServer(int port) {
        theServer = new TheServer(port, msg -> Platform.runLater(() -> handleServerMessage(msg)));
        new Thread(theServer).start();
        portLabel.setText(String.valueOf(port));
    }

    public void stopServer() {
        if (theServer != null) {
            theServer.stopServer();
            theServer = null;
        }
    }

    private void handleServerMessage(ServerMessage sm) {
        int index = sm.getClientId() - 1;
        if (sm.getStatus().equals("connected")) {
            logArea.getItems().set(index, "Client " + sm.getClientId() + " connected");
        }
        if (sm.getStatus().equals("disconnected")) {
            logArea.getItems().set(index, "Client " + sm.getClientId() + " disconnected");
        }
        if (sm.getClientId() > 0) {
            updateClientTable(sm);
        }
    }

    private void updateClientTable(ServerMessage sm) {
        for (int i = 0; i < clientTableData.size(); i++) {
            if (clientTableData.get(i).getClientId() == sm.getClientId()) {
                clientTableData.set(i, sm);
                return;
            }
        }
        clientTableData.add(sm);
    }
}
