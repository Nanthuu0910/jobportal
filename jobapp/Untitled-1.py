import smtplib
# creates SMTP session
s = smtplib.SMTP('smtp.gmail.com', 587)
# start TLS for security
s.starttls()
# Authentication
s.login("nanthunanthu92004@gmail.com", "aysd xjif hpne iaoo")
# message to be sent
message = "Message_you_need_to_send"
# sending the mail
s.sendmail("nanthunanthu92004@gmail.com", "jnanthana2004@gmail.com", message)
# terminating the session
s.quit()