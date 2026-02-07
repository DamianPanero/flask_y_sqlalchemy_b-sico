import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, sessionmaker, declarative_base
from flask import Flask, request, jsonify

app=Flask(__name__)

#SQLALquemy
db=sa.create_engine('sqlite:///lab.db')
Session=sessionmaker(bind=db)
Base=declarative_base()

class Experimento(Base):
    __tablename__="experimentos"
    id:Mapped[int]=mapped_column(primary_key=True,autoincrement=True)
    nombre:Mapped[str]=mapped_column(nullable=False)

    def __repr__(self):
        return f"<Experimento(id={self.id}, nombre={self.nombre})>"
    
    def to_dict(self):
        return {"id":self.id, "nombre":self.nombre}

Base.metadata.create_all(db)

#Flask

@app.get('/experimentos')
def get_experimentos():
    with Session() as session:
        exps=session.query(Experimento).all()
        return jsonify([e.to_dict() for e in exps])
    
@app.get('/experimentos/<int:exp_id>')
def get_experimento(exp_id):
    with Session() as session:
        exp=session.get(Experimento, exp_id)

        if not exp:
            return {"error":f"No se encontro el experimento con id:{exp_id}"},404
    return jsonify(exp.to_dict())

@app.post('/experimentos')
def create_experimento():
    data=request.get_json()
    
    if not data or not data.get("nombre"):
        return {"error":"Se debe ingresar un nombre"}, 400
    
    try:#con el if manejo solo lo que envia el cliente, con esto manejo otros tipos de errores inesperados de la DB
        with Session() as session:
            exp=Experimento(nombre=data["nombre"])
            session.add(exp)
            session.commit()
            session.refresh(exp) #actualiza el objeto de python para que sepa que id se le asigna
            return jsonify(exp.to_dict()),201
    except Exception as e:
        return {"error":f"Error al crear experimento: {str(e)}"},500
    
@app.put('/experimentos/<int:exp_id>')
def update_experimento(exp_id):
    data=request.get_json()
    if not data or not data.get("nombre"):
        return {"error":"Se debe ingresar el nombre del experimento"},400
    try:
        with Session() as session:
            exp=session.get(Experimento,exp_id)

            if not exp:
                return {"error":f"El experimento con id:{exp_id} no se encontro"},404
            exp.nombre=data["nombre"]
            session.commit()
            session.refresh(exp)
            return jsonify(exp.to_dict()),200
    except Exception as e:
        return {"error":f"error al actualizar el experimento:{str(e)}"},500
    
@app.delete('/experimentos/<int:exp_id>')
def delete_exp(exp_id):
    try:
        with Session() as session:
            exp=session.get(Experimento,exp_id)
            if not exp:
                return {"error":"experimento no encontrado"},404
            session.delete(exp)
            session.commit()
            return {"message":"El experimento se elimino correctamente"},200
    except Exception as e:
        return {"error":f"error al eliminar el experimento:{str(e)}"},500


if __name__=="__main__":
    app.run(port=8000, debug=True)

















