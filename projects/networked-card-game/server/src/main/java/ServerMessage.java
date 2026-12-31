import java.io.Serializable;

public class ServerMessage implements Serializable {

    private int clientId;
    private String status;
    private Integer numPlay;
    private Integer totalBet;
    private Integer gameWinnings;
    private Integer totalWinnings;

    public int getClientId() { return clientId; }
    public String getStatus() { return status; }
    public Integer getNumPlay() { return numPlay; }
    public Integer getTotalBet() { return totalBet; }
    public Integer getGameWinnings() { return gameWinnings; }
    public Integer getTotalWinnings() { return totalWinnings; }

    public ServerMessage setClientId(int id) { clientId = id; return this; }
    public ServerMessage setStatus(String s) { status = s; return this; }
    public ServerMessage setNumPlay(int n) { numPlay = n; return this; }
    public ServerMessage setTotalBet(int bet) { totalBet = bet; return this; }
    public ServerMessage setGameWinnings(int w) { gameWinnings = w; return this; }
    public ServerMessage setTotalWinnings(int t) { totalWinnings = t; return this; }
}
