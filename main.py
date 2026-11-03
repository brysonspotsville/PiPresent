import tkinter as tk
from tkinter import messagebox
from models import courses

window = tk.Tk()
window.title('PiPresent')
window.geometry('900x600')

#functions
def login():
    professor_id = professor_entry.get()
    code = code_entry.get()

    if len(code) != 6:
        messagebox.showinfo('Invalid Code', 'Please enter a 6-digit code.')
        return
    for course in courses:
        if (code == course.access_code and
                professor_id == course.professor.professor_id):
            course_label.config(text = f'{course.course_id} - {course.course_name}')
            login_frame.pack_forget()
            dashboard_frame.pack(expand = True, fill = 'both')
            return
    messagebox.showinfo('Invalid Code', 'Course code not recognized.')


def logout():
    dashboard_frame.pack_forget()
    code_entry.delete(0, tk.END)
    login_frame.pack(expand = True)

def validate_code(code):
    return code.isdigit() and len(code) <= 6 or code == ''
validation = window.register(validate_code)

#login ui

login_frame = tk.Frame(window)
login_frame.pack(expand = True)

title_label = tk.Label(login_frame, text = 'PiPresent', font = ('Segoe UI', 28, 'bold'))
title_label.grid(row = 0, column = 0 , pady = 20)

professor_label = tk.Label(login_frame, text = 'Professor ID', font = ('Segoe UI', 12))
professor_label.grid(row = 1, column = 0, pady = 5)

professor_entry = tk.Entry(login_frame, width = 20, justify = 'center')
professor_entry.grid(row = 2, column = 0, pady = 5)

ent_label = tk.Label (login_frame, text='Enter course access code', font = ('Segoe UI', 12))
ent_label.grid(row = 3, column = 0, pady = 10)

code_entry = tk.Entry(login_frame,
                      width = 30,
                      justify = 'center',
                      show = '*',
                      validate = 'key',
                      validatecommand = (validation, '%P'))
code_entry.grid(row = 4, column = 0, pady = 10)

login_button = tk.Button(login_frame, text = 'Login', font = ('Segoe UI', 12, 'bold'), width=15, command = login)
login_button.grid(row = 5, column = 0, pady = 20)

#dashboard ui

dashboard_frame = tk.Frame(window)
dashboard_title = tk.Label(dashboard_frame,
                           text = 'Attendance Dashboard',
                           font = ('Segoe UI', 12,))
dashboard_title.pack(pady = 20)

course_label = tk.Label(dashboard_frame,
                         text = 'No course selected',
                         font=('Segoe UI', 16))
course_label.pack(pady = 10)
logout_button = tk.Button(dashboard_frame,
                          text = 'Logout',
                          command = logout,)
logout_button.pack(pady = 10)

student_box.ListBox = tk.Listbox(dashboard_frame,)
window.mainloop()