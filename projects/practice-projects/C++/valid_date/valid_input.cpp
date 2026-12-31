#include <iostream>

using namespace std;

int month31days[] = {1,3,5,7,8,10,12};
int month30days[] = {4,6,9,11};

bool isLeapYear(int year){
  bool leapYear = false;

  if (year % 4 == 0){
    if (year % 100 == 0){
      if (year % 400 == 0){
        leapYear = true;
      }
    }
    else{
      leapYear = true;
    }
  }
  return leapYear;
}

bool validMonth(int month){
  if (month < 1 || month > 12){
    return false;
  }
  return true;
}

bool validDay(int month, int day, int year){
  if (day < 1){
    return false;
  }

  for (int i : month31days){
    if (month == i){
      if (day > 31){
        return false;
      }
    }
  }

  for (int i : month30days){
    if (month == i){
      if (day > 30){
        return false;
      }
    }
  } 

  if (month == 2){
    if (isLeapYear(year)){
      if (day > 29){
        return false;
      }
    }
    else{
      if (day > 28){
        return false;
      }
    }   
  }

  return true;
}

bool validTime(string time){
  if (time.length() != 8 || time.at(2) != ':' || time.at(5) != ':'){
    return false;
  }
  else{
    int hour = stoi(time.substr(0,2));
    int minute = stoi(time.substr(3,2));
    int second = stoi(time.substr(6,2));

    if (hour < 0 || hour > 23){
        return false;
    }
    if (minute > 59  || minute < 0 ||second > 59 || second < 0){
        return false;
    }
  }
  return true;
}

bool validDate(string date){
  if (date.length() != 10 || date.at(2) != '/' || date.at(5) != '/'){
    cout << "Basic";
    return false;
  }
  else{
    int month = stoi(date.substr(0,2));
    int day = stoi(date.substr(3,5));
    int year = stoi(date.substr(6,10));

    if (!validMonth(month)){
      return false;
    }
    if (!validDay(month, day, year)){
      return false;
    }
  }
  return true;
}

int main()
{
    string input;

    cout << "Enter: ";
    cin >> input;

   if (validTime(input)){
    cout << "Valid!" << endl;
   }else{
    cout << "Wrong!!" << endl;
   }
    return 0;
}
