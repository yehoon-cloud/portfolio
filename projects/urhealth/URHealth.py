

import tkinter as tk
from tkinter import *
import questionnaire as qu
from questionnaire import *
import subprocess
import sys
from pathlib import Path
from Mentalhealth_resources import recommend_resources, RESOURCES

root = tk.Tk()
root.configure(bg='lavender')

root.title("URHealth")
root.geometry("450x500")

content_frame = tk.Frame(root, bg = "lavender")
content_frame.pack(fill = "both", expand = True)

questionType = 0
opt = StringVar(value="0")
questionNum = 1
scaleReverse = False
answerArr = []

nframe = None
oneLabel = None
twoLabel = None
threeLabel = None
fourLabel = None
fiveLabel = None
nframe1 = None
option1 = None
option2= None
option3 = None
option4 = None
option5= None
label2 = None
contButton = None
yesButton = None
noButtpon = None

question = [] 

questionnaire = qu.Questionnaire()
database = qu.Database()

if len(sys.argv) < 2:
    raise ValueError("Missing user ID")

user_id = int(sys.argv[1])

check_in_id = database.create_check_in(user_id)
daily_questions = questionnaire.get_daily_questions(10)

for questions in daily_questions:
    question.append(questions)

def scaleQuestion():
    global nframe
    global oneLabel
    global twoLabel
    global threeLabel
    global fourLabel
    global fiveLabel
    global nframe1
    global option1
    global option2
    global option3
    global option4
    global option5
    scaleMeaning = tk.Label(content_frame, text = "Please rate from 1 (Lowest/None) to 5 (Highest/Very High)")
    scaleMeaning.pack(pady=(10, 10))
    nframe = tk.Frame(
        content_frame, 
        bg='lavender',
        height=10, 
        width=200 
    )
    nframe.pack(padx=10, pady=(100,0))
    oneLabel = tk.Label(nframe, text="1", bg='lavender',fg = "black", font=("Helvetica", 12))
    oneLabel.pack(side=tk.LEFT,padx=10)
    twoLabel = tk.Label(nframe, text="2",bg='lavender', fg = "black", font=("Helvetica", 12))
    twoLabel.pack(side=tk.LEFT,padx=10)
    threeLabel = tk.Label(nframe, text="3", bg='lavender',fg = "black", font=("Helvetica", 12))
    threeLabel.pack(side=tk.LEFT,padx=10)
    fourLabel = tk.Label(nframe, text="4", bg='lavender',fg = "black", font=("Helvetica", 12))
    fourLabel.pack(side=tk.LEFT,padx=10)
    fiveLabel = tk.Label(nframe, text="5", bg='lavender',fg = "black", font=("Helvetica", 12))
    fiveLabel.pack(side=tk.LEFT,padx=10)

    nframe1 = tk.Frame(
        content_frame, 
        bg='lavender',
        height=10, 
        width=200
    )
    nframe1.pack(padx=10, pady=(20,0))
    option1 = tk.Radiobutton(nframe1, variable=opt, value="1", bg='lavender', command=quSelected)
    option1.pack(side=tk.LEFT,padx=1)
    option2 = tk.Radiobutton(nframe1, variable=opt, value="2", bg='lavender', command=quSelected)
    option2.pack(side=tk.LEFT,padx=1)
    option3 = tk.Radiobutton(nframe1, variable=opt, value="3", bg='lavender', command=quSelected)
    option3.pack(side=tk.LEFT,padx=1)
    option4 = tk.Radiobutton(nframe1, variable=opt, value="4", bg='lavender', command=quSelected)
    option4.pack(side=tk.LEFT,padx=1)
    option5 = tk.Radiobutton(nframe1, variable=opt, value="5", bg='lavender', command=quSelected)
    option5.pack(side=tk.LEFT,padx=1)

def quSelected():
    if str(opt.get()) != "0":
        contButton.config(state=tk.NORMAL)

def hrsQuestion():
    global nframe
    global questionType
    nframe = tk.Frame(
        content_frame, 
        bg='lavender',
        height=100, 
        width=200
    )
    nframe.pack( pady=50)
    for options in ["None", "less Than 4", "5-6", "7-8", "8+"]:
        Radiobutton(nframe, text=options, variable=opt, value=options).pack(anchor="w")
    questionType = 1

def YNQuestion():
    global nframe
    global yesButton
    global noButton
    global questionType
    nframe = tk.Frame(
        content_frame, 
        bg='lavender',
        height=25, 
        width=200
    )
    nframe.pack(padx=10, pady=(100,50))
    yesButton = tk.Button(nframe, text="Yes", command=yesAns,bg="green", fg="black", height=2, width=10)
    yesButton.pack(side=tk.LEFT,padx=5)
    noButton = tk.Button(nframe, text="No", command=noAns,bg="red", fg="black", height=2, width=10)
    noButton.pack(side=tk.LEFT,padx=5)
    questionType = 2
def yesAns():
    global opt
    opt = StringVar(value="yes")
    contButton.config(state=tk.NORMAL)
def noAns():
    global opt
    opt = StringVar(value="no")
    contButton.config(state=tk.NORMAL)

def printOpt():
    global opt
    global questionNum

    ans = None
    if questionType == 0:
        ans = str(opt.get())
        answerArr.append(ans)
    else:
        ans = str(opt.get())
        answerArr.append(ans)

    
    questionNum = questionNum + 1
    opt = StringVar(value="0")
    if questionNum < 11:
        root.after_idle(changeWindow)
    else:
        root.after_idle(getResults)
        

def show_resources(topic, recommendations=None):

    clear_content()

    title = tk.Label(
        content_frame,
        text=topic + " Resources",
        fg="black",
        bg="light gray",
        font=("Helvetica", 16)
    )

    title.pack(pady=(30, 20))

    resources = RESOURCES.get(topic, [])

    if not resources:

        label = tk.Label(
            content_frame,
            text="No resources found.",
            fg="black",
            bg="light gray",
            font=("Helvetica", 12)
        )

        label.pack(pady=10)

    else:
        for resource in resources:

            resource_label = tk.Label(
                content_frame,
                text=resource,
                fg="black",
                bg="light gray",
                font=("Helvetica", 12),
                wraplength=600
            )

            resource_label.pack(
                pady=10,
                padx=20
            )

    back_button = tk.Button(
        content_frame,
        text="Back",
        command=lambda: show_recommended_resources(recommendations)
    )

    back_button.pack(
        pady=(30, 10)
    )

def show_recommended_resources(recommendations):

    clear_content()

    title = tk.Label(
        content_frame,
        text="Recommended Resources",
        fg="black",
        bg="light gray",
        font=("Helvetica", 16)
    )

    title.pack(pady=(30, 20))

    if not recommendations:

        label = tk.Label(
            content_frame,
            text="No specific resources were recommended.",
            fg="black",
            bg="light gray",
            font=("Helvetica", 12)
        )

        label.pack(pady=10)

        return

    for category, topics in recommendations.items():

        category_label = tk.Label(
            content_frame,
            text=category,
            fg="black",
            bg="light gray",
            font=("Helvetica", 13)
        )

        category_label.pack(
            pady=(15, 5)
        )

        for topic in topics:

            resource_button = tk.Button(
                content_frame,
                text=topic,
                command=lambda t=topic: show_resources(t, recommendations)
            )

            resource_button.pack(
                pady=5
            )
            
    back_button = tk.Button(
        content_frame,
        text="Back to Results",
        command=back_to_results,
        bg="white",
        fg="black",
        font=("Helvetica", 11),
        height=2,
        width=20
    )

    back_button.pack(pady=(30, 10))

def back_to_results():
    getResults()
    
def getResults():
    global label2
    
    

    clear_content()
    x = 0
    while x < 10:
        answer = convert_answer(
            answerArr[x],
            question[x].response_type
        )

        response = questionnaire.add_response(question[x], answer)

        database.save_response(check_in_id, response)
        x = x + 1

    total_score = questionnaire.calculate_total_score()
    category_scores = questionnaire.calculate_category_avg()
    
    recommendations = recommend_resources(category_scores)

    database.save_total_score(check_in_id, total_score)

    for category, score in category_scores.items():
        database.save_category_score(
            check_in_id,
            category,
            score
        )

    
    print("Total score:", total_score)
    tot = "Total score: " + str(total_score)
    label2 = tk.Label(
        content_frame, 
        text=tot, 
        fg = "black", 
        font=("Helvetica")
    )
    label2.pack()
    print()
    newF = tk.Frame(
        content_frame, 
        bg="light gray"
    )
    newF.pack(pady=(50,0))
    label3 = tk.Label(newF, text="Category scores: ", fg = "white",bg="light gray", font=("Helvetica"))
    label3.pack(pady=(0,10))
    print("Category scores: ")
    for category, score in category_scores.items():
        print(f"{category}: {score:.2f}")
        cat = str(f"{category}: {score:.2f}")
        lLabel = tk.Label(newF, text=cat, fg = "white",bg="light gray", font=("Helvetica"))
        lLabel.pack(pady=(0,10), anchor="w")
    

    resources_button = tk.Button(
        newF,
        text="Resources",
        command=lambda: show_recommended_resources(
            recommendations
        ),
        font=("Helvetica", 11)
    )

    resources_button.pack(
        pady=(20, 10)
    )

    dashboard_button = tk.Button(
        content_frame,
        text = "Return to Dashboard",
        command = return_to_dashboard,
        bg = "white",
        fg = "black",
        font = ("Helvetica", 14),
        height = 2,
        width = 20
    )
    dashboard_button.pack(pady = 20)

def clear_content():
    for widget in content_frame.winfo_children():
        widget.destroy()

def changeWindow():
    global label2
    global contButton
    global questionType

    clear_content()

    nextQuestion = "Question " + str(questionNum) + ": \n" + question[questionNum - 1].question
    label2 = tk.Label(
        content_frame, 
        text=nextQuestion,
        fg = "black", 
        bg = "lavender",
        font=("Helvetica"), 
        wraplength=400
    )

    label2.pack()
    root.update_idletasks()

    if question[questionNum - 1].response_type == "scale":
        questionType = 0
    else:
        questionType = 1

    if questionType == 0:
        scaleQuestion()
    elif questionType == 1:
        YNQuestion()
    elif questionType == 2:
        hrsQuestion()

    if questionNum < 10:
        contButton = tk.Button(
            content_frame, 
            text="continue", 
            command=printOpt,
            bg="white", 
            fg="black", 
            height=5, 
            width=20, 
            state=tk.DISABLED
        )
        contButton.pack()
        if questionNum > 1:
            backButton = tk.Button(
                content_frame, 
                text="previous", 
                command=recallQuestion,
                bg="white", 
                fg="black", 
                height=5, 
                width=20, 
            )
            backButton.pack()
    else:
        contButton = tk.Button(
            content_frame, 
            text="Get results", 
            command=printOpt,
            bg="white", 
            fg="black", 
            height=5, 
            width=20, 
            state=tk.DISABLED
        )
        contButton.pack()
        backButton = tk.Button(
            content_frame, 
            text="previous", 
            command=recallQuestion,
            bg="white", 
            fg="black", 
            height=5, 
            width=20, 
        )
        backButton.pack()

def recallQuestion():
    global opt
    global questionNum
    questionNum = questionNum - 1
    
    if questionNum > 0:
        opt = StringVar(value=answerArr[questionNum-1])
        del answerArr[questionNum-1]
        root.after_idle(changeWindow)
    else:
        root.after_idle(getResults)

def return_to_dashboard():
    main_file = Path(__file__).with_name("main.py")

    subprocess.Popen([
        sys.executable,
        str(main_file), 
        str(user_id)
    ])
    root.destroy()
    
def discliamerPage():
    clear_content()
    content_frame.pack_forget()
    newFrame = tk.Frame(
        root,
        bg = "lavender"
        )
    newFrame.pack()
    newLabel = tk.Label(
        newFrame,
        text = "Disclaimer:",
        font=("Helvetica", 20, "bold"),
        bg = "lavender"
        )
    newLabel.pack(pady=(10,50))

    paragraphFrame = tk.Frame(
        root,
        bg = "white"
        )
    paragraphFrame.pack(pady=(10, 10))

    disclaimMsg = "The content, features, tools, and information provided by URHealth are for informational, educational, and general wellness purposes only. URHealth is not a healthcare provider, medical device, licensed therapist, psychiatrist, psychologist, or counselor. Nothing contained in this app should be construed as, or used as a substitute for, professional medical advice, diagnosis, or treatment."

    disclamerLabel = tk.Label(
        paragraphFrame,
        text = disclaimMsg,
        font=("Helvetica", 16),
        wraplength=400
        )
    disclamerLabel.pack()

    continueFrame = tk.Frame(root)
    continueFrame.pack(pady=(20,0))
    continueBtn = tk.Button(continueFrame,text="Agree & continue" , command=lambda: changeWindowHelper(newFrame, paragraphFrame, disclamerLabel, continueFrame))
    continueBtn.pack()
    

def changeWindowHelper(frame1, frame2, frame3, frame4):
    frame1.pack_forget()
    frame2.pack_forget()
    frame3.pack_forget()
    frame4.pack_forget()
    content_frame.pack()
    changeWindow()

label = tk.Label(
    content_frame, 
    text="UR Health", 
    bg="lavender", 
    font=("Helvetica", 20)
)
label.pack(pady=50)
checkInbutton = tk.Button(
    content_frame, 
    text="Check-In", 
    command=lambda: root.after_idle(discliamerPage),
    bg="white", 
    fg="black", 
    height=5, 
    width=20
)
checkInbutton.pack(pady=75)

root.mainloop()
