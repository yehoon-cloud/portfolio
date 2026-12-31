#include <iostream>
#include <string>
#include <fstream>
#include <sstream>

using namespace std;

int main(){
    ifstream inputFile;
    string filename = "";
    string line;
    int location = 0;

    cout << "Filename: ";
    cin >> filename;

    inputFile.open(filename);
    if (!inputFile.is_open()){
        cout << "Error" << endl;
    }

    getline(inputFile, line);

    string station_id;
    string stationname;
    string date;
    string daytype;
    string rides;

    location = line.find(',');
    station_id = line.substr(0,location);
    line = line.substr(location + 1, line.length());

    location = line.find(',');
    stationname = line.substr(0,location);
    line = line.substr(location + 1, line.length());

    location = line.find(',');
    date = line.substr(0,location);
    line = line.substr(location + 1, line.length());

    location = line.find(',');
    daytype = line.substr(0,location);
    line = line.substr(location + 1, line.length());

    location = line.find(',');
    rides = line.substr(0,location);
    line = line.substr(location + 1, line.length());

    cout << station_id << "/ " << stationname << "/ " << date << "/ " << daytype << "/ " << rides << endl;

    return 0;
}
