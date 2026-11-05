import tkinter as tk
from tkinter import messagebox
from models import courses
from tkinter import simpledialog

window = tk.Tk()
window.title('PiPresent')
window.geometry('900x600')

active_course = None
attendance = {}

#functions
def login():
    global active_course
    professor_id = professor_entry.get()
    code = code_entry.get()

    if professor_entry.get() == '':
        messagebox.showinfo('Error', 'Please enter a valid professor ID.')

    if len(code) != 6:
        messagebox.showinfo('Invalid Code', 'Please enter a 6-digit code.')
        return
    for course in courses:
        if (code == course.access_code and
                professor_id == course.professor.professor_id):

            active_course = course

            course_label.config(text = f'{course.course_id} - {course.course_name}')

            attendance.clear()
            load_roster(course)

            login_frame.pack_forget()
            dashboard_frame.pack(expand = True, fill = 'both')
            return
    messagebox.showinfo('Invalid Code', 'Course code not recognized.')


def logout():
    global active_course
    dashboard_frame.pack_forget()
    code_entry.delete(0, tk.END)
    login_frame.pack(expand = True)
    active_course = None

def validate_code(code):
    return code.isdigit() and len(code) <= 6 or code == ''
validation = window.register(validate_code)

def load_roster(course):
    roster_listbox.delete(0, tk.END)

    for student in course.students:
        status = attendance.get(student.student_id, 'Not Checked In')

        roster_listbox.insert(tk.END,
                              f'{student.student_id}  |  {student.name}  |  Seat {student.seat_number}  |  {status}'
                              )

def check_in_student():
    if active_course is None:
        messagebox.showinfo('Error', 'No active course selected.')
        return

    student_id = student_id_entry.get().strip()

    if student_id == '':
        messagebox.showinfo('Error', 'Please enter a student ID.')
        return
    for student in active_course.students:
        if student.student_id == student_id:
            if attendance.get(student_id) =='Present':
                messagebox.showinfo(
                    'Already Checked In',
                    'This student has already been checked in.'
                )
        else:
            messagebox.showinfo('Error', 'This student is not enrolled to this course.')
            return
        professor_code = simpledialog.askstring(
            'Professor Authorization',
            'Enter your course access code',
            show='*',
            parent=window
        )
        if professor_code is None:
            return

        if professor_code !=active_course.access_code:
            messagebox.showinfo(
                'Authorization Failed',
                'Incorrect course access code.'
            )
            return
        attendance[student_id] = 'Present'

        load_roster(active_course)

        student_id_entry.delete(0, tk.END)

        messagebox.showinfo(
            'Success',
            f'{student.name} has been checked in.'
        )
        return
    messagebox.showinfo(
        'Invalid Student ID',
        'This student is not enrolled in this course.'
    )

#gui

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

# student roster

roster_label = tk.Label(dashboard_frame,
                        text = 'Student roster',
                        font = ('Segoe UI', 16, 'bold')
                        )
roster_label.pack(pady = 10)

roster_listbox = tk.Listbox(dashboard_frame,
                            width = 55,
                            height = 10,
                            font = ('Segoe UI', 11)
                            )

roster_listbox.pack(pady = 10)

checkin_label = tk.Label(dashboard_frame,
                         text = 'Student ID Check-In',
                         font = ('Segoe UI', 12, 'bold')
                         )
checkin_label.pack(pady = 5)

student_id_entry = tk.Entry(dashboard_frame,
                            width = 25)
student_id_entry.pack(pady = 5)

checkin_button = tk.Button(dashboard_frame,
                           text = 'Check In',
                           command = check_in_student)

checkin_button.pack(pady = 5)

logout_button = tk.Button(dashboard_frame,
                          text = 'Logout',
                          command = logout,)
logout_button.pack(pady = 10)


window.mainloop()