# Postgresql Set-up Instructions  
  
### Ubuntu / WSL  
  
### 1. Update package lists  
```  
sudo apt update  
```  
  
### 2. Install PostgreSQL  
```  
sudo apt install -y postgresql postgresql-contrib  
```  
  
### Start the postgreSQL service  
```  
sudo service posgresql start
```  
  
Verify that it is running. It will also give you the port  
```  
sudo service postgresql status  
```  
It should say something like it is running/active.  
  
### Entering the postgresql shell  
```  
sudo -u postgresql  
```  
If this works, you should be in.  
You can do two things now, either stick with the default user or create your own user.  
Make sure you're within the psqlshell before continuing...
  
#### Sticking with default user  
NOTE: This is the easiest option, you don't have to do anything besides create a password you will need to remember.  
  
Creates new password for default user
```  
ALTER USER postgres PASSWORD 'new_password_within_this_string_here';
```  
  
That's it. Hopefully you remembered your password.  
  
#### Creating a new user  
  
Creates new user  
```  
CREATE USER ben WITH PASSWORD 'very_strong_password';  
```  
  
Gives new user db creation privileges  
```  
ALTER USER ben CREATEDB;  
```  
  
Leave the shell  
```  
\q  
```  
  
Go back into the shell as the newly created user  
```  
psql -U ben
```  

Thats it! Continue to creating the db.  
  
### Creating a db  
```  
createdb -u ben dbname  
```  
  
OR if you're within the shell then type in  
```  
CREATE DATABASE dbname;  
```  
  
That's it for creating the db!  
Continue to accessing the db  
  
### Accessing the db  
NOTE: Make sure you're within the postgresql shell.  
  
```  
\c dbname  
```  
  
After that, it should say something like "You are now connected to database "dbname" as user "ben".  
If that's the case, then you should be good for postgres.  
Now click this link to go to the environment set up. I'm assuming you don't have an environment if you didn't have postgresql set up yet.  
[Environment Instructions](ENVIRONMENT_SET_UP.md)