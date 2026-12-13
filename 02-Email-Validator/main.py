from validator import validate_email

print("===================================")
print("       EMAIL ADDRESS VALIDATOR")
print("===================================")

email = input("Enter your email address: ")

result = validate_email(email)

if result == True:
    print("Congratulations! Your email is VALID.")

else:
    print("Sorry! Your email is INVALID.")


