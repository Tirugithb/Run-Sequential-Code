import subprocess

files_to_run = [
    "Samsung_Galaxy_A13_Schedule.py",
    "Samsung_Galaxy_Tab_Active4_Pro_Schedule.py",
    "Zoom_Support_Schedule.py",
    "Google Play System Update.py"
]

# EMAIL LIST
receiver_email_list = ["venkata.siva.prasad.bhagavatula@medtronic.com","tirumala.manda@medtronic.com","rajesh.janga@medtronic.com","abiram.balasubramanian@medtronic.com","erica.a.parker-baiocco@medtronic.com","lance.a.roehlke@medtronic.com","thavandavakkamdevarajan.deepantarun@medtronic.com","jordan.a.bell@medtronic.com","munni.shaik@medtronic.com","srinivas.soma@medtronic.com","venkatesh.kadiri@medtronic.com","rajesh.palakunnath@medtronic.com","frances.b.mcafee@medtronic.com","irfan.mohammed2@medtronic.com","kirankumar.kanithi@medtronic.com","chanakyarao.neredukomma@medtronic.com"]

# list into a single string
email_arg = ",".join(receiver_email_list)

for file in files_to_run:
    print(f"\n==============================")
    print(f"Running: {file}")
    print(f"==============================\n")
    subprocess.run(["python",file,email_arg], check=True)

print("\nAll scripts executed successfully!")
