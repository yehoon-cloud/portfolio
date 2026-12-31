import turtle
import time
import os
from playsound import playsound
import threading
import tkinter as tk

os.chdir(os.path.dirname(os.path.abspath(__file__)))

turtle.setup(1200,600)

turtle.title("Box Breathing")

background = turtle.Screen()

back_button = tk.Button(
    background.getcanvas().winfo_toplevel(),
    text="Back to activities",
    command=lambda: os._exit(2),
    bg="#E2ECE6", fg="#2D4745",
    activebackground="#D3E4DB", relief="flat",
    font=("Arial", 11, "bold"), padx=14, pady=7,
)
back_button.place(x=18, y=16)

turtle.addshape("assets/four.gif")
turtle.addshape("assets/three.gif")
turtle.addshape("assets/two.gif")
turtle.addshape("assets/one.gif")
turtle.addshape("assets/start.gif")
turtle.addshape("assets/rules.gif")
turtle.addshape("assets/begin.gif")
turtle.addshape("assets/stop.gif")
turtle.addshape("assets/logo.gif")
turtle.addshape("assets/lady.gif")

background.bgcolor("red")

text = turtle.Turtle()
text.hideturtle()
text.penup()
text.goto(-75, 250)
text.write("box breathing", font=("arial",18, 'bold'))

dash = turtle.Turtle()
dash.pensize(15)
dash.pencolor('violet')
dash.hideturtle()

text1 = turtle.Turtle()
text1.hideturtle()
text1.penup()
text1.goto(-75, -150)

background.tracer(0)

num4 = turtle.Turtle()
num4.shape("assets/four.gif")
num4.penup()
num4.goto(0,100)
num4.hideturtle()

num3 = turtle.Turtle()
num3.shape("assets/three.gif")
num3.penup()
num3.goto(0,85)
num3.hideturtle()

num2 = turtle.Turtle()
num2.shape("assets/two.gif")
num2.penup()
num2.goto(5,85)
num2.hideturtle()

num1 = turtle.Turtle()
num1.shape("assets/one.gif")
num1.penup()
num1.goto(0,85)
num1.hideturtle()

loopCounter = 12

prevTime = time.perf_counter()

startBttn = turtle.Turtle()
begin = turtle.Turtle()
rulesT = turtle.Turtle()
stopBtton = turtle.Turtle()
logo = turtle.Turtle()
lady = turtle.Turtle()
lady2 = turtle.Turtle()
begin.hideturtle()
rulesT.hideturtle()
stopBtton.hideturtle()

def waitFunc(waitTime):
    global prevTime
    interval = float(waitTime)

    while True:
        currTime = time.perf_counter()
        if currTime - prevTime >= interval:
            prevTime = currTime
            background.update()
            break

def breathingLoop(x, y):
    global loopCounter
    dash.showturtle()
    begin.hideturtle()
    rulesT.hideturtle()
    stopBtton.shape("assets/stop.gif")
    stopBtton.penup()
    stopBtton.goto(0, -250)
    stopBtton.showturtle()
    stopBtton.onclick(finished)
    while loopCounter > 0:
    
        dash.penup()
        dash.goto(100,0)
        waitFunc(1)
        if loopCounter == 0:
            break
        threading.Thread(target=playsound, args=('assets/backgroundMusic2.mp3',)).start()
        dash.speed(1)
        dash.pendown()
        dash.goto(50,0)
        num1.showturtle()
        text1.clear()
        text1.write("breath in ...1", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(0,0)
        num1.hideturtle()
        num2.showturtle()
        text1.clear()
        text1.write("breath in ...2", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(-50,0)
        num2.hideturtle()
        num3.showturtle()
        text1.clear()
        text1.write("breath in ...3", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(-100,0)
        num3.hideturtle()
        num4.showturtle()
        text1.clear()
        text1.write("breath in ...4", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(-100,50)
        num4.hideturtle()
        num1.showturtle()
        text1.clear()
        text1.write("hold ...1", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(-100,100)
        num1.hideturtle()
        num2.showturtle()
        text1.clear()
        text1.write("hold ...2", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(-100,150)
        num2.hideturtle()
        num3.showturtle()
        text1.clear()
        text1.write("hold ...3", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(-100,200)
        num3.hideturtle()
        num4.showturtle()
        text1.clear()
        text1.write("hold ...4", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(-50,200)
        num4.hideturtle()
        num1.showturtle()
        text1.clear()
        text1.write("breath out ...1", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(0,200)
        num1.hideturtle()
        num2.showturtle()
        text1.clear()
        text1.write("breath out ...2", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(50,200)
        num2.hideturtle()
        num3.showturtle()
        text1.clear()
        text1.write("breath out ...3", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(100,200)
        num3.hideturtle()
        num4.showturtle()
        text1.clear()
        text1.write("breath in ...4", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(100,150)
        num4.hideturtle()
        num1.showturtle()
        text1.clear()
        text1.write("hold ...1", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(100,100)
        num1.hideturtle()
        num2.showturtle()
        text1.clear()
        text1.write("hold ...2", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(100,50)
        num2.hideturtle()
        num3.showturtle()
        text1.clear()
        text1.write("hold ...3", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
        dash.speed(1)
        dash.pendown()
        dash.goto(100,0)
        num3.hideturtle()
        num4.showturtle()
        text1.clear()
        text1.write("hold ...4", font=("arial",18, 'bold'))
        waitFunc(1)
        if loopCounter == 0:
            break
    
        dash.clear()
        text1.clear()
        num4.hideturtle()
        loopCounter = loopCounter - 1
    finished(0,0)   

def rules(x,y):
    global begin
    startBttn.hideturtle()
    logo.hideturtle()
    rulesT.shape("assets/rules.gif")
    rulesT.showturtle()
    background.update()
    waitFunc(2)
    begin = turtle.Turtle()
    begin.shape("assets/begin.gif")
    begin.penup()
    begin.goto(-0, -250)
    begin.showturtle()
    begin.onclick(breathingLoop)
    background.update()

def finished(x, y):
    global loopCounter
    text1.clear()
    text1.goto(-125, 150)
    text1.pencolor('white')
    text1.write("box breathing complete! \nreturning to activities page..", font=("arial",16, 'bold'))
    num4.hideturtle()
    num3.hideturtle()
    num2.hideturtle()
    num1.hideturtle()
    dash.hideturtle()
    stopBtton.hideturtle()
    dash.clear()
    loopCounter = 0
    background.update()
    waitFunc(2)
    os._exit(0)

logo.shape("assets/logo.gif")
logo.penup()
logo.goto(0,100)
logo.showturtle()

lady.shape("assets/lady.gif")
lady.penup()
lady.goto(425, 0)
lady.showturtle()

lady2.shape("assets/lady.gif")
lady2.penup()
lady2.goto(-425, 0)
lady2.showturtle()

startBttn.shape("assets/start.gif")
startBttn.onclick(rules)
startBttn.penup()
startBttn.goto(0,-100)
startBttn.showturtle()
background.update()

background.listen()
turtle.mainloop()
background.mainloop()
