import java.io.ObjectInputStream;
import java.io.ObjectOutputStream;
import java.net.Socket;
import java.util.ArrayList;
import java.util.Collections;
import java.util.function.Consumer;

class ClientRunnable implements Runnable {

    final int count;
    private final Socket connection;
    private final Consumer<ServerMessage> callback;
    private final TheServer server;
    private ObjectOutputStream out;
    private ObjectInputStream in;

    ClientRunnable(Socket socket, int id, Consumer<ServerMessage> callback, TheServer server) {
        this.connection = socket;
        this.count = id;
        this.callback = callback;
        this.server = server;
    }

    @Override
    public void run() {
        try {
            out = new ObjectOutputStream(connection.getOutputStream());
            in = new ObjectInputStream(connection.getInputStream());
            connection.setTcpNoDelay(true);
        } catch (Exception e) {
            shutdown();
            return;
        }

        while (true) {
            try {
                PokerInfo info = (PokerInfo) in.readObject();
                handle(info);
                out.reset();
                out.writeObject(info);
            } catch (Exception e) {
                server.removeClient(this);
                break;
            }
        }
        shutdown();
    }

    private void handle(PokerInfo info) {
        String command = info.getCommand();
        if (command.equals("deal")) deal(info);
        else if (command.equals("play")) play(info);
        else if (command.equals("fold")) fold(info);
        else if (command.equals("freshStart")) freshStart(info);
    }

    private void deal(PokerInfo info) {
        Deck deck = new Deck();
        ArrayList<Card> playerHand = deck.draw();
        ArrayList<Card> dealerHand = deck.draw();

        ArrayList<Card> playerHandGUI = new ArrayList<>(playerHand);
        ArrayList<Card> dealerHandGUI = new ArrayList<>(dealerHand);
        Collections.shuffle(playerHandGUI);
        Collections.shuffle(dealerHandGUI);

        info.setPlayerHand(playerHand);
        info.setDealerHand(dealerHand);
        info.setPlayerHandGUI(playerHandGUI);
        info.setDealerHandGUI(dealerHandGUI);

        int total = info.getAnteBet() + info.getPlayBet() + info.getPairPlus();
        callback.accept(new ServerMessage()
                .setStatus("deal")
                .setClientId(count)
                .setTotalBet(total)
                .setNumPlay(info.getNumPlay()));
    }

    private void play(PokerInfo info) {
        int ante = info.getAnteBet();
        int play = info.getPlayBet();
        int pp = info.getPairPlus();

        int gameWinnings = ThreeCardLogic.evalGameWinning(info.getPlayerHand(), info.getDealerHand(), ante, play);
        int ppWinnings = ThreeCardLogic.evalPPWinning(info.getPlayerHand(), pp);
        int net = gameWinnings + ppWinnings;

        info.setGameWinnings(gameWinnings);
        info.setPairPlusWinnings(ppWinnings);
        info.addToTotal(net);
        info.incrementNumPlay();

        sendResult(info, ante + play + pp, net);
    }

    private void fold(PokerInfo info) {
        int ante = info.getAnteBet();
        int pp = info.getPairPlus();

        int ppWinnings = ThreeCardLogic.evalPPWinning(info.getPlayerHand(), pp);
        int net = ppWinnings - ante;

        info.setGameWinnings(-ante);
        info.setPairPlusWinnings(ppWinnings);
        info.addToTotal(net);
        info.incrementNumPlay();

        sendResult(info, ante + pp, net);
    }

    private void sendResult(PokerInfo info, int totalBet, int net) {
        callback.accept(new ServerMessage()
                .setStatus("result")
                .setClientId(count)
                .setTotalBet(totalBet)
                .setGameWinnings(net)
                .setTotalWinnings(info.getTotalWinnings())
                .setNumPlay(info.getNumPlay()));
    }

    private void freshStart(PokerInfo info) {
        callback.accept(new ServerMessage()
                .setStatus("freshStart")
                .setClientId(count)
                .setTotalWinnings(info.getTotalWinnings()));
    }

    void shutdown() {
        try {
            if (in != null) in.close();
            if (out != null) out.close();
            if (!connection.isClosed()) connection.close();
        } catch (Exception ignored) {}
    }
}
