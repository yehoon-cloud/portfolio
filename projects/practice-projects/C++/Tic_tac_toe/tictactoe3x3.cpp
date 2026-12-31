#include <iostream>
#include <cctype>
#include <string>
using namespace std;

void printGameBoard(char board[3][3]){
    cout << "   |   |   " << endl;
    cout << " " << board[0][0] << " | " << board[0][1] << " | " << board[0][2] << endl;
    cout << "___|___|___" << endl;
    cout << "   |   |   " << endl;
    cout << " " << board[1][0] << " | " << board[1][1] << " | " << board[1][2] << endl;
    cout << "___|___|___" << endl;
    cout << "   |   |   " << endl;
    cout << " " << board[2][0] << " | " << board[2][1] << " | " << board[2][2] << endl;
    cout << "   |   |   " << endl;
}

int main() {
    char board[3][3] ={
        {' ',' ',' '},
        {' ',' ',' '},
        {' ',' ',' '}
    };

    const char playerX = 'X';
    const char playerO = 'O';
    char currentPlayer = playerX;
    char winner = ' ';

    int row = -1;
    int column = -1;

    for (int i = 0; i < 9; i++){

        printGameBoard(board);

        if (winner != ' '){
            break;
        }

        cout << "Current Player is " << currentPlayer << endl;
        while (true){
            cout << "Enter row column from 0-2: ";
            cin >> row >> column;

            if (row > 2 || row < 0 || column > 2 || column < 0){
                cout << "****************************************"<< endl;
                cout << "Invalid input, re-enter row and column from 0-2" << endl;
            }
            else if (board[row][column] != ' '){
                cout << "****************************************"<< endl;
                cout << "Tile is full, try again." << endl;
            }
            else {
                break;
            }
            row = -1;
            column = -1;
            cin.clear(); //clear error flags
            cin.ignore(10000, '\n'); //discard values
        }

        board[row][column] = currentPlayer;
        currentPlayer = (currentPlayer == playerX) ? playerO : playerX;

        for (int r = 0; r < 3; r++){
            if (board[r][0] != ' ' && board[r][0] == board[r][1] && board[r][1] == board[r][2]){
                winner = board[r][0];
                break;
            }
        }

        for (int c = 0; c < 3; c++){
            if (board[0][c] != ' ' && board[0][c] == board[1][c] && board[1][c] == board[2][c]){
                winner = board[0][c];
                break;
            }
        }

        if (board[0][0] != ' ' && board[0][0] == board[1][1] && board[1][1] == board[2][2]){
            winner = board[0][0];
            break;
        }
        else if (board[0][2] != ' ' && board[0][2] == board[1][1] && board[1][1] == board[2][0]){
            winner = board[0][0];
            break;
        }
    }

    if (winner != ' '){
        cout << "Player" << winner << " is the winner!" << endl;
    }
    else{
        cout << "Tie!" << endl;
    }

    return 0;
}