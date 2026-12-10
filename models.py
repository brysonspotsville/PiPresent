class Student:
    def __init__(self, student_id, name, seat_number):
        self.student_id = student_id
        self.name = name
        self.seat_number = seat_number

class Course:
    def __init__(self, course_id, course_name, access_code, professor, students):
        self.course_id = course_id
        self.course_name = course_name
        self.access_code = access_code
        self.professor = professor
        self.students = students

class Professor:
    def __init__(self, professor_id, name):
        self.professor_id = professor_id
        self.name = name
#TESTING

professor1 = Professor('001', 'Mardini')
student1 = Student('H01350283', 'Bryson Spotsville', 1)
student2 = Student('H01359845', 'Jaden Grumme', 2)
student3 = Student('H01343072', 'Zach Moore', 3)
student4 = Student('TEST004', 'John Doe', 4)
student5 = Student('H03195842', 'Olivia Bennett', 5)
student6 = Student('H06710483', 'Marcus Reed', 6)
student7 = Student('H02583917', 'Sophia Carter', 7)
student8 = Student('H09364125', 'Daniel Brooks', 8)
student9 = Student('H04618270', 'Isabella Hayes', 9)
student10 = Student('H07139586', 'Caleb Foster', 10)
student11 = Student('H01847263', 'Ava Mitchell', 11)
student12 = Student('H05928314', 'Noah Richardson', 12)
student13 = Student('H08261549', 'Emily Collins', 13)
roster = [student1, student2, student3, student5,
        student6,
        student7,
        student8,
        student9,
        student10,
        student11,]
roster2 = [student7,student8, student9, student10, student11]

course1 = Course('COSC1352-02','Programming Fundamentals','123456', professor1, roster)
course2 = Course('MATH1314-01', 'College Algebra', '654321', professor1, roster2)
courses = [course1, course2]