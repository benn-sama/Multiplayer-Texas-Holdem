# Environment Set up Instructions  
  
## Database URL set up
NOTE: First you will need to know your db name, your user name, password, and which port the db is in.  
  
### Forming your DB URL string  
You will have to remember the following:  
1. User  
2. User Password (you must know this yourself)
3. IP (usually localhost)  
4. Port number  
5. DB Name  

This will give you the most information about your current postgresql instance.  
Make sure you're already inside the actual db, not the postgres shell to make it much easier.
```  
\conninfo  
```  
  
It should say something along the lines of:  
"You are connected to database "poker" as user "ben" via socket in "/var/run/postgresql" at port "5432"."  
  
Currently we have:  
User = ben  
User password = strongpassword  
IP = localhost  
Port number = 5432  
DB name = poker  
  
Now we make it into a string.  
It should look like this:  
postgresql://ben:strongpassword@localhost:5432/poker  
  
That is your DB URL.  
Continue to set up .env.  
  
## Actual Environment set up  
NOTE: Make sure you have your DB URL.  
  
Create a '.env' file inside the server directory.  
Inside the .env file, put it your DB URL instead of the exampl  
```  
DATABASE_URL=postgresql://ben:strongpassword@localhost:5432/poker  
```  
  
BOOM thats it. You shoud be good now for everything.  
NOTE: Secret_key would be in the .env too. DO NOT push your DB_URL into the repo.