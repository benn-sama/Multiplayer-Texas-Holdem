from security.auth import hash_password, verify_password

# tests verify password
def test_verify_password():
  passwords = ["Strongpassword123", "notSoWeak981", "passwordH492", "y0Uc79nF1ndM3"]
  hashed_passwords = []

  # hash all passwords inside
  for pw in passwords:
    hashed_pass = hash_password(pw)
    hashed_passwords.append(hashed_pass)

  for pw, hash_pw in zip(passwords, hashed_passwords):
    if not verify_password(pw, hash_pw):
      raise ValueError("Plain password and hashed passwords are different...\n\n")
    
test_verify_password()