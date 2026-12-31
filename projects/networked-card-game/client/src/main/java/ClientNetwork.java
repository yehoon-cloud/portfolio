import java.io.EOFException;
import java.io.IOException;
import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.net.Socket;

import javafx.application.Platform;

public class ClientNetwork implements Runnable {

    private final int port;
    private final String ip;
    private Socket socket;
    private ObjectOutputStream out;
    private ObjectInputStream in;
    private GameController controller;
    private boolean connected = false;

    public ClientNetwork(int port, String ip) {
        this.port = port;
        this.ip = ip;
    }

    public void setGameController(GameController controller) {
        this.controller = controller;
    }

    public boolean connect() {
        try {
            socket = new Socket(ip, port);
            out = new ObjectOutputStream(socket.getOutputStream());
            out.flush();
            in = new ObjectInputStream(socket.getInputStream());
            connected = true;
            return true;
        } catch (IOException e) {
            return false;
        }
    }

    @Override
    public void run() {
        try {
            while (connected) {
                PokerInfo info = (PokerInfo) in.readObject();
                Platform.runLater(() -> controller.update(info));
            }
        } catch (EOFException e) {
            Platform.runLater(controller::serverDisconnected);
        } catch (Exception e) {
            // Connection failed; close below.
        }
        close();
    }

    public void send(PokerInfo info) {
        try {
            out.reset();
            out.writeObject(info);
            out.flush();
        } catch (IOException ignored) {}
    }

    private void close() {
        try {
            if (in != null) in.close();
            if (out != null) out.close();
            if (socket != null && !socket.isClosed()) socket.close();
        } catch (IOException ignored) {}
    }
}
