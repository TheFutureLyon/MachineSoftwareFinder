import csv
import sys
import os
import tkinter as tk
import json
import tkinter.filedialog

directoryPath = ""
most_recent_file = ""
most_recent_time = 0
programList = []

#Directory selection
with open('Config.json', 'r') as f:
    config = json.load(f)
    directoryPath = config.get("DirectoryPath", [""])[0]
    if not directoryPath:
        directoryPath = tkinter.filedialog.askdirectory(title="Select Directory")
        config["DirectoryPath"] = [directoryPath]
        with open('Config.json', 'w') as f:
            json.dump(config, f, indent=4)



#Main window
window = tk.Tk()
window.lift()
window.attributes('-topmost', True)
window.after_idle(window.attributes, '-topmost', False)
window.title("Software Finder")
window.geometry("600x400")

ignoredPrograms = []

excluded_json_path = 'ExcludedFiles.json'
if not os.path.exists(excluded_json_path):
    with open(excluded_json_path, 'w') as f:
        json.dump({"ignoredPrograms": []}, f, indent=4)

# iterate over the files in the directory using os.scandir
for item in os.scandir(directoryPath):
    if item.is_file() and item.name.lower() != "desktop.ini":
        # get the modification time of the file using entry.stat().st_mtime_ns
        mod_time = item.stat().st_mtime_ns
        if mod_time > most_recent_time:
            # update the most recent file and its modification time
            most_recent_file = item.name
            most_recent_time = mod_time 

fullFile = os.path.join(directoryPath, most_recent_file)


def on_search():
    with open(fullFile, 'r') as csvfile:
        with open('ExcludedFiles.json', 'r') as json_file:
            data = json.load(json_file)
            ignoredPrograms.clear()
            ignoredPrograms.extend(data.get("ignoredPrograms", []))
        reader = csv.reader(csvfile)
        results_listbox.delete(0, tk.END)
        next(reader)

        userInput = entry.get()
        matches = []
        # iterate over the rows in the CSV file
        for row in reader:
            if userInput.lower() in [cell.lower() for cell in row]:
                if row[4] in ignoredPrograms:
                    continue
                matches.append(row[4])
                programList.append(row[4])
        # Sort matches alphabetically
        for program in sorted(matches, key=str.lower):
            results_listbox.insert(tk.END, program)

def on_exclude():
    selected_items = results_listbox.curselection()
    if not selected_items:
        return  # No item selected

    for index in selected_items:
        program = results_listbox.get(index)
        write_json(program)
        results_listbox.delete(index)

# Function to append new data to JSON file
def write_json(new_data, filename='ExcludedFiles.json'):
    with open(filename, 'r+') as file:
        # Load existing data into a dictionary
        file_data = json.load(file)
        
        # Append new data to the 'emp_details' list
        file_data["ignoredPrograms"].append(new_data)
        
        # Move the cursor to the beginning of the file
        file.seek(0)
        
        # Write the updated data back to the file
        json.dump(file_data, file, indent=4)



entry = tk.Entry(window)
entry.pack()
search_button = tk.Button(window, text="Search", command=on_search)
search_button.pack(padx=10, pady=5)
softwareExclude = tk.Button(window, text = "Exclude Software", command=on_exclude)
softwareExclude.pack(padx=10, pady=5)

results_listbox = tk.Listbox(window, width=50, height=40)
results_listbox.pack(padx=10, pady=10)



window.mainloop()