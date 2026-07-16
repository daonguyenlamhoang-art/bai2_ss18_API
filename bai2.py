# GET
@app.get("/classrooms/{classroom_id}",response_model=ClassroomDetailResponse)
def get_classroom_detail(classroom_id: int,db: Session = Depends(get_db)):
    classroom = (db.query(Classroom).filter(Classroom.id == classroom_id).first())

    if classroom is None:
        raise HTTPException(
            status_code=404,
            detail="Lớp học không tồn tại"
        )

    students = (db.query(Student).filter(Student.classroom_id == classroom_id).order_by(Student.id).all())

    return {
        "id": classroom.id,
        "class_name": classroom.class_name,
        "status": classroom.status,
        "capacity": classroom.capacity,
        "students": students
    }

# PUT
@app.put("/students/{student_id}/transfer",response_model=StudentResponse)
def transfer_student(student_id: int,data: TransferClassRequest,db: Session = Depends(get_db)):
    student = (db.query(Student).filter(Student.id == student_id).first())

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Sinh viên không tồn tại"
        )

    target_classroom = (db.query(Classroom).filter(Classroom.id == data.new_classroom_id).first())

    if target_classroom is None:
        raise HTTPException(
            status_code=404,
            detail="Lớp học không tồn tại"
        )

    if target_classroom.status == "CLOSED":
        raise HTTPException(
            status_code=400,
            detail="Lớp học đã đóng"
        )

    current_count = (db.query(Student).filter(Student.classroom_id == data.new_classroom_id).count())

    if current_count >= target_classroom.capacity:
        raise HTTPException(
            status_code=400,
            detail="Lớp học đã đủ sinh viên"
        )

    student.classroom_id = data.new_classroom_id

    db.commit()
    db.refresh(student)

    return student