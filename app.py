from flask import Flask, render_template,request,jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy  import ForeignKey,UniqueConstraint,select
from flask_migrate import Migrate
from dotenv import load_dotenv
import os


class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

app = Flask(__name__)

migrate = Migrate(app,db)

load_dotenv

app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get('PGSQL_URI')



db.init_app(app)

class User(db.Model):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(unique=True)

class Skills(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=True)



class Task(db.Model):
    __table_args__ = (
        UniqueConstraint("user_id","name", name="uq_id_name"),
        )
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(unique=False)
    difficulty: Mapped[str] = mapped_column()
    skill_id: Mapped[int] = mapped_column(ForeignKey("skills.id"))
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    completed: Mapped[bool] = mapped_column(default=False)

class UserSkills(db.Model):
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"),primary_key=True)
    skill_id: Mapped[int] = mapped_column(ForeignKey("skills.id"),primary_key=True)
    xp: Mapped[int] = mapped_column(default=0)


with app.app_context():
   


    
    cleaning_skill = Skills(name="cleaning")
    repair_skill = Skills(name="Repair")
    yard_work = Skills(name="yard work")
    hobbies = Skills(name="hobbies")
        
    skill_list = [cleaning_skill,repair_skill,yard_work,hobbies]
    for skill in skill_list:
        if(not db.session.execute(select(Skills).where(Skills.name == skill.name)).first()):
            db.session.add(skill)

    
    db.session.commit()

@app.route("/")
def home():
    return render_template('app.html')

@app.route('/create',methods=['POST'])
def create():
    data = request.get_json()

    if not data:
        return jsonify({'error':'missing data'})
    
    new_user = User(username=data['username'])
    db.session.add(new_user)
    db.session.flush()
    skills = db.session.execute(select(Skills)).scalars().all()

    for skill in skills:
        new_user_skill = UserSkills(skill_id=skill.id,user_id=new_user.id,)
        db.session.add(new_user_skill)
    db.session.commit()
    return jsonify({'message': 'user created succesfully!', 'id':new_user.id})


