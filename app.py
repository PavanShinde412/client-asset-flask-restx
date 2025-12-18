from flask import Flask #imported Flask from flask
from flask_sqlalchemy import SQLAlchemy #imported Sqlalchemy to work with the clientdb
from datetime import datetime #to get time for created_by
from flask_restx import Api, Resource, fields  #imported required model from flask_restx

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://postgres:Pavan412@localhost/clientdb'  #connected postgresql with flask
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False  #it is being used to avoid unneccsary tracking of sqlalchemy / or avoid warnings

db=SQLAlchemy(app)   #conneting sqlalchemy  with  flask

api =  Api(
    app, 
    title='CLIENT and ASSET app',
    version='1.0',
    description='Task of Flask using postgresql and sqlalchemy'
)   #integrated flaskrestx to sturcture rest api and swagger ui to work with it

class Client(db.Model):
    __tablename__ = 'clients'

    client_id = db.Column(db.Integer, primary_key = True)
    client_name = db.Column(db.String(50))
    email = db.Column(db.String(50),unique=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)    #craeted a client model with 4 atrributes from whiich client id is primay key

class Asset(db.Model):
    __tablename__ = 'assets'

    asset_id = db.Column(db.Integer, primary_key = True)
    client_id = db.Column(db.Integer, db.ForeignKey('clients.client_id'))
    asset_type = db.Column(db.String(50))
    asset_value = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)    #craeted a asset model with asset_id primary and client_id is foreignkey to client model mapping 

client_model = api.model('Client',{
    'client_name': fields.String(required=True),
    'email': fields.String(required=True)
})     #client model to to get input box in swagger ui 

client_update_model = api.model('ClientUpdate',{
    'client_name': fields.String(required=True),
    'email': fields.String(required=True)
})

client_patch_model = api.model('ClientPatch',{
    'client_name': fields.String(required=False),
    'email': fields.String(required=False)
})

@api.route('/clients')
class ClientAPI(Resource):  

    @api.expect(client_model)    #used to see input box propely
    def post(self):
        data = api.payload
        client = Client(
            client_name = data['client_name'],
            email = data['email']
        )  # to get input from user in swagger ui 
        db.session.add(client)#adding data in table 
        db.session.commit()#saving the transction 
        return {'message': 'client created inside db succefully'}, 201

    def get(self):
        clients = db.session.query(Client).order_by(Client.client_id).all() #it ewill return object 
        result = []# to give json format like structew we will add data in this list 
        for c in clients: #iterate beetween all clients in database 
            result.append({
                'client_id': c.client_id,
                'client_name': c.client_name,
                'email': c.email,
                'created_at': c.created_at.isoformat()
            })
        return result, 200   # it will return the all presnt clients


@api.route('/clients/<int:client_id>')
class Client_update(Resource):

    @api.expect(client_update_model)
    def put(self, client_id):
        client = db.session.get(Client, client_id)
        if not client:
            return {'message':'client not found'},404
        data = api.payload
        client.client_name = data['client_name']
        client.email = data['email']
        db.session.commit()
        return {'message':'client fully updated'},200

    @api.expect(client_patch_model)
    def patch(self, client_id):
        client = db.session.get(Client, client_id)
        if not client:
            return {'message':'client not found'},404
        data = api.payload
        if 'client_name' in data:
            client.client_name = data['client_name']
        if 'email' in data:
            client.email = data['email']
        db.session.commit()
        return {'message':'client partially updated'},200

    def delete(self, client_id):
        client = db.session.get(Client, client_id)
        if not client:
            return {'message':'client not found'},404
        db.session.delete(client)
        db.session.commit()
        return {'message':'client deleted successfully'},200

asset_model = api.model('Asset',{
    'asset_type': fields.String(required=True),
    'asset_value': fields.Integer(required=True)
})    #asset model to to get input box in swagger ui foor asset type and asset value

asset_patch_model = api.model('AssetPatch',{
    'asset_type': fields.String(required=False),
    'asset_value': fields.Integer(required=False)
})

@api.route('/clients/<int:client_id>/assets')
class ClientAssetAPI(Resource):

    @api.expect(asset_model)
    def post(self, client_id):
        asset = Asset(
            client_id = client_id,
            asset_type = api.payload['asset_type'],
            asset_value = api.payload['asset_value']
        )
        db.session.add(asset)
        db.session.commit()
        return {'message':'asset added successfully'},201

    def get(self, client_id):
        assets = db.session.query(Asset).filter_by(client_id=client_id).all()
        result = []
        for a in assets:
            result.append({
                'asset_id':a.asset_id,
                'asset_type':a.asset_type,
                'asset_value':a.asset_value,
                'created_at':a.created_at.isoformat()
            })
        return result,200

    @api.expect(asset_patch_model)
    def patch(self, client_id):
        asset = db.session.query(Asset).filter_by(client_id=client_id).first()
        if not asset:
            return {'message':'asset not found'},404
        data = api.payload
        if 'asset_type' in data:
            asset.asset_type = data['asset_type']
        if 'asset_value' in data:
            asset.asset_value = data['asset_value']
        db.session.commit()
        return {'message':'asset partially updated'},200

    def delete(self, client_id):
        asset = db.session.query(Asset).filter_by(client_id=client_id).first()
        if not asset:
            return {'message':'asset not found'},404
        db.session.delete(asset)
        db.session.commit()
        return {'message':'asset deleted successfully'},200

@app.route('/')
def home():
    return "Created the basic flask app"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()   #to create table according to models
    app.run(debug=True)