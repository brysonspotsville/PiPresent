import tkinter as tk
import csv
from tkinter import messagebox
from models import courses
from scanner_sensor import ScannerSensor
from tkinter import simpledialog
from tkinter import filedialog
from datetime import datetime

window = tk.Tk()
window.title('PiPresent')
window.geometry('900x600')

active_course = None
attendance = {}
session_finalized = False
flagged_ids = set()

#functions
def login():
    global active_course
    global session_finalized
    professor_id = professor_entry.get()
    code = code_entry.get()

    if professor_id == '':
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
            session_finalized = False
            load_roster(course)
            update_headcount()

            login_frame.pack_forget()
            dashboard_frame.pack(expand = True, fill = 'both')
            student_id_entry.focus_set()
            return
    messagebox.showinfo('Invalid', 'Professor ID or Course code not recognized.')

def logout():
    global active_course
    dashboard_frame.pack_forget()
    code_entry.delete(0, tk.END)
    login_frame.pack(expand = True)
    active_course = None
    student_id_entry.delete(0, tk.END)

def validate_code(code):
    return code.isdigit() and len(code) <= 6 or code == ''
validation = window.register(validate_code)

def load_roster(course):
    roster_listbox.delete(0, tk.END)

    for student in course.students:
        record = attendance.get(student.student_id)

        if record is None:
            status = 'Not Checked In'
            arrival = '--'
        else:
            status = record['status']
            arrival = record['arrival']

        roster_listbox.insert(tk.END,
                              f'{student.student_id}  |  {student.name}  |  Seat {student.seat_number}  |  {status}  |  {arrival}'
                              )

def record_attendance(student):
    attendance[student.student_id] = {
        'status' : 'Present',
        'arrival': datetime.now().strftime('%I:%M:%S %p')

    }
    load_roster(active_course)
    update_headcount()
    student_id_entry.focus_set()

def check_in_student(event = None):
    if active_course is None:
        messagebox.showinfo('Error', 'No active course selected.')
        return
    if session_finalized:
        messagebox.showinfo('Notice', 'Attendance is Finalized.')
        return
    student_id = student_id_entry.get().strip()
    student_id_entry.delete(0, tk.END)
    
    if student_id:
        suspicious_scan = scanner_sensor.register_scan(student_id)
        
    if suspicious_scan:
        flagged_ids.update(scanner_sensor.scanned_ids)
        
        review_label.config(
            text='REVIEW REQUIRED: Multiple IDs scanned',
            fg='red'
    )

    if student_id == '':
        messagebox.showinfo('Error', 'Please enter a student ID.')
        return
    for student in active_course.students:
        if student.student_id == student_id:
            if student_id in attendance:
                messagebox.showinfo(
                    'Already Checked In',
                    'This student has already been checked in.'
                )
                return
            record_attendance(student)
            return
    messagebox.showinfo(
        'Invalid Student ID',
        'This student is not enrolled in this course.'
    )

def manual_checkin():
    if active_course is None:
        messagebox.showinfo('Error', 'No active course selected.')
        return
    if session_finalized:
        messagebox.showinfo('Notice', 'Attendance is Finalized.')
        return
    student_id = simpledialog.askstring('Manual Check-In',
                                        'Enter the student ID:',
                                        parent = window)
    if student_id is None:
        return
    student_id = student_id.strip()
    if student_id == '':
        messagebox.showinfo('Error', 'Please enter a student ID.')
        return
    for student in active_course.students:
        if student.student_id == student_id:

            if student_id in attendance:
                messagebox.showinfo(
                    'Already Checked In',
                    'This student has already been checked in.'
                )
                return
            professor_code = simpledialog.askstring(
                'Professor Authorization',
                'Enter Access code:',
                show = '*',
                parent = window
            )
            if professor_code is None:
                return
            if professor_code != active_course.access_code:
                messagebox.showinfo(
                    'Authorization Failed',
                    'Incorrect course access code'
                )
                return
            record_attendance(student)
            messagebox.showinfo(
                'Success',
                f'{student.name} has been checked in manually.'
            )
            return
    messagebox.showinfo(
        'Invalid Student ID',
        'This student is not enrolled in this course.'
    )

def update_headcount():
    if active_course is None:
        return

    checked_in = 0

    for student in active_course.students:
        if student.student_id in attendance:
            if attendance[student.student_id]['status'] == 'Present':
                checked_in += 1

    total_students = len(active_course.students)

    attendance_label.config(text = f'Checked in: {checked_in}/{total_students}')

def finalize_attendance():
    global session_finalized

    if active_course is None:
        return

    if session_finalized:
        messagebox.showinfo('Notice', 'Attendance already finalized.')
        return

    for student in active_course.students:
        if student.student_id not in attendance:
            attendance[student.student_id] = {
                'status' : 'Absent',
                'arrival': '--'
            }
    session_finalized = True

    load_roster(active_course)
    update_headcount()

    export_choice = messagebox.askyesno('Attendance Finalized', 'Attendance has been finalized for this session.\n\n'
                        'Would you like to export the attendance report as a CSV file?'
                                        )
    if export_choice:
        export_attendance()

def export_attendance():
    if active_course is None:
        return

    if not session_finalized:
        messagebox.showinfo('Session Not Finalized', 'Finalize attendance before exporting.'
                            )
        return

    filename = filedialog.asksaveasfilename(
        defaultextension = '.csv',
        filetypes = [('CSV files', '*.csv')],
        initialfile=f'{active_course.course_id}_{datetime.now():%Y-%m-%d}.csv'
    )
    if not filename:
        return

    with open(filename, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)

        writer.writerow([
            'Student ID',
            'Name',
            'Seat',
            'Status',
            'Arrival'
        ])
        for student in active_course.students:
            record = attendance[student.student_id]

            writer.writerow([
                student.student_id,
                student.name,
                student.seat_number,
                record['status'],
                record['arrival']
            ])
    messagebox.showinfo(
        'Export Successful',
        'Attendance exported successfully.'
    )

def monitor_scanner():
    person_detected = scanner_sensor.update()
    
    if person_detected:
        sensor_label.config(
        text='.',
        font=('Segoe UI', 11, 'bold'),
        fg='red'
    )
    else:
        sensor_label.config(
        text=' '
    )
        
    window.after(100, monitor_scanner)
    
def review_attendance():
    if not flagged_ids:
        messagebox.showinfo(
            'Attendance Review',
            'There are no students requiring review.'
        )
        return

    review_window = tk.Toplevel(window)
    review_window.title('PiPresent - Attendance Review')
    review_window.geometry('450x350')
    
    review_window.transient(window)
    review_window.grab_set()
    review_window.focus_force()

    title = tk.Label(
        review_window,
        text='Students Flagged for Review',
        font=('Segoe UI', 14, 'bold')
    )
    title.pack(pady=15)

    flagged_listbox = tk.Listbox(
        review_window,
        width=50,
        height=10,
        font=('Segoe UI', 11),
        selectmode = tk.SINGLE,
        exportselection=False
    )
    flagged_listbox.pack(pady=10)

    for student_id in sorted(flagged_ids):
        flagged_listbox.insert(tk.END, student_id)
        
    flagged_listbox.focus_set()

    
    def undo_selected():
        selection = flagged_listbox.curselection()

        if not selection:
            messagebox.showinfo('Notice', 'Select a student first.')
            return

        student_id = flagged_listbox.get(selection[0])

        if undo_checkin(student_id):
            flagged_ids.discard(student_id)
            flagged_listbox.delete(selection[0])

            if not flagged_ids:
                review_label.config(
                    text='Review Alerts: None',
                    fg='green'
                )
            else:
                review_label.config(
                    text=f'Review Required: {len(flagged_ids)} IDs flagged',
                    fg='red'
                )
    
    def confirm_selected():
        selection = flagged_listbox.curselection()

        if not selection:
            messagebox.showinfo('Notice', 'Select a student first.')
            return

        student_id = flagged_listbox.get(selection[0])

        flagged_ids.discard(student_id)
        flagged_listbox.delete(selection[0])

        if not flagged_ids:
            review_label.config(
                text='Review Alerts: None',
                fg='green'
            )
        else:
            review_label.config(
                text=f'Review Required: {len(flagged_ids)} IDs flagged',
                fg='red'
        )
        
    button_frame = tk.Frame(review_window)
    button_frame.pack(pady=15)

    
    undo_button = tk.Button(
        button_frame,
        text='Undo Check-In',
        command=undo_selected
)
    undo_button.pack(side='left', padx=5)

    confirm_button = tk.Button(
        button_frame,
        text='Confirm Present',
        command=confirm_selected
)
    confirm_button.pack(side='left', padx=5)

    close_button = tk.Button(
        button_frame,
        text='Close',
        command=review_window.destroy
)
    close_button.pack(side='left', padx=5)
    


def undo_checkin(student_id):
    if student_id not in attendance:
        messagebox.showinfo(
            'Notice',
            'This student is not currently checked in.'
        )
        

    professor_code = simpledialog.askstring(
        'Professor Authorization',
        'Enter your course access code:',
        show='*',
        parent=window
    )

    if professor_code != active_course.access_code:
        messagebox.showinfo(
            'Authorization Failed',
            'Incorrect course access code.'
        )
        return False

    del attendance[student_id]

    load_roster(active_course)
    update_headcount()

    messagebox.showinfo(
        'Check-In Reversed',
        f'{student_id} is now Not Checked In.'
    )
    return True
def close_application():
    scanner_sensor.close()
    window.destroy()
########################################################################################################################
#gui

login_frame = tk.Frame(window)
login_frame.pack(expand = True)

scanner_sensor = ScannerSensor()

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

header_frame = tk.Frame(dashboard_frame)
header_frame.pack(fill='x', padx=5, pady=5)

dashboard_title = tk.Label(dashboard_frame,
                           text = 'Attendance Dashboard',
                           font = ('Segoe UI', 12,))
dashboard_title.pack(pady = 20)

course_label = tk.Label(header_frame,
                         text = 'No course selected',
                         font=('Segoe UI', 16))
course_label.pack(side='left', pady = 10)

content_frame = tk.Frame(dashboard_frame)
content_frame.pack(fill = 'both', expand = True, padx = 5, pady = 5)



#Left column: student roster

roster_frame = tk.Frame(content_frame)
roster_frame.pack(side='left',
                  fill='both',
                  padx=10
                  )

#right column professor controls
control_frame = tk.Frame(content_frame)
control_frame.pack(side='right',
                   expand=True,
                   fill='y',
                   padx=10)

roster_label = tk.Label(roster_frame,
                        text = 'Student roster',
                        font = ('Segoe UI', 16, 'bold')
                        )
roster_label.pack(pady = 10)

roster_listbox = tk.Listbox(roster_frame,
                            width = 70,
                            height = 10,
                            font = ('Segoe UI', 11),
                            justify = tk.CENTER,
                            )

roster_listbox.pack(pady = 10)


attendance_label = tk.Label(control_frame,
                            text='Head Count: 0/0',
                            font=('Segoe UI', 14, 'bold')
                            )
attendance_label.pack(pady = 10)

checkin_label = tk.Label(control_frame,
                         text = 'Scan Student ID',
                         font = ('Segoe UI', 12, 'bold')
                         )
checkin_label.pack(pady = 5)

student_id_entry = tk.Entry(control_frame,
                            width = 25)
student_id_entry.pack(pady = 5)
student_id_entry.bind('<Return>', check_in_student)

checkin_button = tk.Button(control_frame,
                           text = 'Manual Check-in',
                           command = manual_checkin
                           )

checkin_button.pack(pady = 5)

sensor_label = tk.Label(
    control_frame,
    text='Scanner: Initializing...',
    font = ('Segoe UI', 12, 'bold')
    )

review_label = tk.Label(
    control_frame,
    text='Review Alerts: None',
    font=('Segoe UI', 12, 'bold'),
    fg='green'
)

review_button = tk.Button(
    control_frame,
    text='Review Attendance',
    font=('Segoe UI', 11, 'bold'),
    command=review_attendance
)

sensor_label.pack(pady=30)
review_label.pack(pady=10)
review_button.pack(pady=10)

finalize_button = tk.Button(dashboard_frame,
                            text = 'Finalize',
                            font = ('Segoe UI', 12, 'bold'),
                            command= finalize_attendance
                            )
finalize_button.pack(pady = 5)

logout_button = tk.Button(header_frame,
                          text = 'Logout',
                          command = logout,)
logout_button.pack(side = 'right', pady = 10)


window.after(100, monitor_scanner)
window.protocol('WM_DELETE_WINDOW', close_application)
window.mainloop()