import java.io.IOException;
import java.net.ServerSocket;
import java.net.Socket;
import java.util.function.Consumer;

public class TheServer implements Runnable {

    static final int MAX_CLIENTS = 8;

    private final int port;
    private final Consumer<ServerMessage> callback;
    private final ClientRunnable[] clientSlots = new ClientRunnable[MAX_CLIENTS];
    private volatile ServerSocket serverSocket;
    private volatile boolean running = true;

    public TheServer(int port, Consumer<ServerMessage> callback) {
        this.port = port;
        this.callback = callback;
    }

    @Override
    public void run() {
        try {
            serverSocket = new ServerSocket(port);
            while (running) {
                Socket socket = serverSocket.accept();

                int id = openSlot();
                if (id == -1) {
                    socket.close();
                    continue;
                }

                ClientRunnable client = new ClientRunnable(socket, id, callback, this);
                clientSlots[id - 1] = client;
                callback.accept(new ServerMessage().setClientId(id).setStatus("connected"));
                new Thread(client).start();
            }
        } catch (IOException e) {
            // Closed by stopServer(), or the port could not be opened.
        } finally {
            stopServer();
        }
    }

    private int openSlot() {
        for (int i = 0; i < MAX_CLIENTS; i++) {
            if (clientSlots[i] == null) return i + 1;
        }
        return -1;
    }

    public void stopServer() {
        running = false;
        try {
            if (serverSocket != null) serverSocket.close();
        } catch (IOException ignored) {}

        for (int i = 0; i < MAX_CLIENTS; i++) {
            if (clientSlots[i] != null) {
                clientSlots[i].shutdown();
                clientSlots[i] = null;
            }
        }
        callback.accept(new ServerMessage().setStatus("server_stopped"));
    }

    public void removeClient(ClientRunnable client) {
        clientSlots[client.count - 1] = null;
        callback.accept(new ServerMessage().setClientId(client.count).setStatus("disconnected"));
    }
}
