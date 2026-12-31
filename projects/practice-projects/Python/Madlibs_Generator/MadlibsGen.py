with open("story.txt", "r") as f:
    story = f.read()

words = set()

startInd_word = -1
endInd_word = -1

target_start = "<"
target_end = ">"

for i, char in enumerate(story):
    if char == target_start:
        startInd_word = i

    if char == target_end and startInd_word != -1:
        word = story[startInd_word: i + 1]
        words.add(word)
        startInd_word = -1

answers = {}

for word in words:
    answer = input("Enter a word for " + word + ": ")
    answers[word] = answer

for word in words:
    story = story.replace(word, answers[word])

print(story)

