from pymongo import MongoClient
from bson.objectid import ObjectId

class AnimalShelter(object):
    """CRUD operations for Animal collection in MongoDB """

    def __init__(self):
        # initializing the MongoClient. This helps to
        # access the MongoDB databses and collections.
        # This is hard-wired to use the aac database, the
        # animals collection, and the aac user.
        # Definitions of the connection string variables are
        # unique to the individual Apporto environment.
        #
        # You must edit the connection variables below to reflect
        # your own instance of MongoDB!
        # 
        # Connection Variables 
        #
        USER = 'aacuser'
        PASS = 'snhu1234'
        HOST ='nv-desktop-services.apporto.com:31962/?directConnection=true&appName=mongosh+1.8.0'
        PORT = 31580
        DB = 'aac'
        COL = 'animals'
        #
        # Initialize connection
        #
        self.client = MongoClient('mongodb://%s:%s@%s:%d' % (USER,PASS,HOST,PORT))
        self.database = self.client['%s' %(DB)]
        self.collection = self.database['%s' % (COL)]

        # Complete this create method to implement the C in CRUD
        def create(self, data):
            if data is not None:
                self.database.animals.insert_one(data) #data should be dictionary

            else:
                raise Exception("Nothing to save becase data parameter is empty")

        # Create method to implement the R un CRUD.
        def read(self, data):
            if data is not None:
                return self.datbase.animals.find(data)
            else: 
                raise Exception("Nothing to find because data parameter is empty")

