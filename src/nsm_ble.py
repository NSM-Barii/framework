    # TEST MODULE WILL BE STARTING BLE FRAMEWORK FROM HERE
 

# UI IMPORTS
from encodings.punycode import T

from rich.table import Table
from rich.live import Live
from rich.panel import Panel


# HACKING IMPORTS
from bleak import BleakClient, BleakScanner


# ETC IMPORTS
import asyncio, os, time, random, threading


# NSM IMPORTS
from nsm_vars import Variables
from nsm_database import DataBase


# CONSTANTS
DataBase = DataBase.Bluetooth
console = Variables.console
LOCK    = Variables.LOCK  


class BLE_Sniffer(): 
    """This will be a ble hacking framework"""



    @classmethod
    async def _ble_discover(cls):
        """This will sniff traffic"""


        devices = await BleakScanner.discover(timeout=60, return_adv=True)

        return devices
    
    
    @staticmethod
    def _get_manuf(manuf):
        """This will parse and get manuf"""


        data = {}

        for key, value in manuf.items():
            data[key] = value.hex()

        return data



    @classmethod
    def _ble_callback(cls, mac_name, adv):
        """This will be a test method for being a callback"""



        c1 = "bold red"
        c2 = "bold yellow"
        c3 = "bold green"
        c4 = "bold red"
        c5 = "bold blue"


        
        try:
         
            #print(str(mac_name).partition(" "))
            mac = str(mac_name).partition(" ")[0]
            name    = str(mac_name).partition(" ")[2] or False                        #adv.local_name or False
            rssi    = adv.rssi
            uuid    = adv.service_uuids or False
            manuf   = DataBase._get_manufacturers(manufacturer_hex=adv.manufacturer_data, verbose=False) 
            vendor  = DataBase._get_vendor_main(mac=mac, verbose=False) if cls.vendor_lookup else  False 
            up_time = time.time()
                            

            data = {
                "rssi": rssi,
                "addr": mac,
                "manuf": manuf,
                "vendor": vendor,
                "name": name,
                "uuid": uuid,
                "up_time": up_time
            }


            cls.live_map[mac] = data


            if mac not in cls.devices:
                
                cls.devices.append(mac); cls.num += 1
                #cls.war_drive[len(cls.devices)] = data. # WILL RETURN SOON // MAYBE LOL
                 
                p1 = c3; p2 = "white"

                if cls.scan:
                    if uuid: cls.table.add_section()
                
                    if cls.vendor_lookup: cls.table.add_row(f"{len(cls.devices)}", f"{rssi}", f"{mac}", f"{manuf}", f"{vendor}", f"{name}",  f"{uuid}")
                    else:             cls.table.add_row(f"{len(cls.devices)}", f"{rssi}", f"{mac}", f"{manuf}", f"{name}",   f"{uuid}")

                    if uuid: cls.table.add_section()
                

                elif cls.war_drive:
                    if cls.vendor_lookup:  console.print(f"[{c2}][+][/{c2}] [{p1}]Addr:[{p2}] {mac} - [{p1}]RSSI:[{p2}] {rssi} - [{p1}]Local_name:[{p2}] {name} - [{p1}]Manufacturer:[{p2}] {manuf} - [{p1}]UUID:[{p2}] {uuid}") 
                    else: console.print(f"[{c2}][{len(cls.devices)}][/{c2}] [{p1}]Addr:[{p2}] {mac} - [{p1}]RSSI:[{p2}] {rssi} - [{p1}]Local_name:[{p2}] {name} - [{p1}]Manufacturer:[{p2}] {manuf} - [{p1}]UUID:[{p2}] {uuid}")

                    cls.panel.renderable = f"Device Count: [{c2}]{cls.num}[/{c2}] - Uptime: [{c2}]{time.time() - cls.start_time:.2f} seconds"



                if cls.scan and cls.num > 50:
                    cls.num = 0
                    console.print(cls.table)
                    cls.table = Table(title="BLE Sniffer", title_style="bold red", border_style="bold purple", style="bold purple", header_style="bold red")
                    if cls.vendor_lookup: cls.table.add_column("#"); cls.table.add_column("RSSI", style=c2); cls.table.add_column("Mac", style=c3); cls.table.add_column("Manufacturer"); cls.table.add_column("vendor", style=c5); cls.table.add_column("Local_name"); cls.table.add_column("UUID", style=c3)
                    else: cls.table.add_column("#"); cls.table.add_column("RSSI", style=c2); cls.table.add_column("Mac", style=c3); cls.table.add_column("Manufacturer", style=c5); cls.table.add_column("Local_name"); cls.table.add_column("UUID", style=c3)



            DataBase.push_results(devices=cls.war_drive, verbose=False)


        except KeyboardInterrupt:   return KeyboardInterrupt
        except Exception as e:  console.print(f"[bold red]Sniffer Exception Error:[bold yellow] {e}") 



    @classmethod
    async def _ble_scanner(cls, scan: bool=False, wardrive: bool=False, timeout=60*60, vendor_lookup=False) -> None:
        """This method previously being called _ble_printer <-- is now a starter method for the ble scan/snif with a callback method that has logic pertaining to parsing ble data"""


        c1 = "bold red"
        c2 = "bold yellow"
        c3 = "bold green"
        c4 = "bold red"
        c5 = "bold blue"


        cls.war_drive = wardrive
        cls.scan      = scan
        cls.vendor_lookup = vendor_lookup

        if wardrive: timeout = 60*60
        cls.start_time = time.time()


        if scan:
            cls.table = Table(title="BLE Sniffer", title_style="bold red", border_style="bold purple", style="bold purple", header_style="bold red")
            if vendor_lookup: cls.table.add_column("#"); cls.table.add_column("RSSI", style=c2); cls.table.add_column("Mac", style=c3); cls.table.add_column("Manufacturer"); cls.table.add_column("vendor", style=c5); cls.table.add_column("Local_name"); cls.table.add_column("UUID", style=c3)
            else: cls.table.add_column("#"); cls.table.add_column("RSSI", style=c2); cls.table.add_column("Mac", style=c3); cls.table.add_column("Manufacturer", style=c5); cls.table.add_column("Local_name"); cls.table.add_column("UUID", style=c3)

        elif wardrive:
            cls.panel = Panel(renderable="Developed by NSM Barii", style="bold red", border_style="bold purple", expand=False)


        cls.devices = []

        try:

            scanner = BleakScanner(detection_callback=cls._ble_callback)
            cls.time_start = time.time()


            with Live(cls.table if scan else cls.panel, console=console, refresh_per_second=.5):
                while time.time() - cls.time_start < int(timeout):
                    

                    #await scanner.discover(return_adv=True, timeout=5)
                    await scanner.start()
                    await asyncio.sleep(timeout)
                    #await scanner.stop()
                    #devices = scanner.discovered_devices_and_advertisement_data
        

        except Exception as e: console.print(f"\n[bold red][-] Exception Error:[yellow] {e}")


    @classmethod
    def main(cls):
        """Run from here"""


        if not Variables.ble_sniffer and not Variables.ble_wardrive: return

        cls.war_drive = {}
        cls.devices = []
        cls.live_map = {}
        cls.num = 0

        scan          = Variables.scan 
        timeout       = Variables.timeout
        wardrive      = Variables.ble_wardrive
        vendor_lookup = Variables.vendor


        try:
            
            
            #if scan or vendor_lookup: from nsm_server import Web_Server; threading.Thread(target=Web_Server.start, args=(console, ), daemon=True).start(); time.sleep(1)
            asyncio.run(BLE_Sniffer._ble_scanner(scan=scan or vendor_lookup, wardrive=wardrive, timeout=timeout, vendor_lookup=vendor_lookup))
            #threading.Thread(target=asyncio.run(BLE_Sniffer._ble_scanner), args=(timeout, vendor_lookup, war_drive, print), daemon=True).start()
        
        
        except KeyboardInterrupt:
            console.print("\n[bold red]Stopping....")
            if scan: DataBase.push_results(devices=cls.war_drive, verbose=False)
        
        except Exception as e:
            console.print(f"[bold red]Sniffer Exception Error:[bold yellow] {e}")
            if scan: DataBase.push_results(devices=cls.war_drive, verbose=False)



        console.print("hiiiiii\n\n\\n\n\nend of loop")


class BLE_Enumerater():
    """This class will be responsible for performing connections --> BLE"""



    async def _connect(target):
        """This method will be responsible for device connection"""

        while True:
            try:

                console.print(f"[bold yellow][*] Attempting Connection...")


                async with BleakClient(target) as client:

                    if client.is_connected:

                        console.print(f"[bold green][+] Successfully Connected to:[red] {target}")

                        
                        # ENUMARATE SERVICES
                        await BLE_Enumerater._enumeration(client=client) 

                        console.print(f"\n\n[bold red][-] Disconnected from:[bold yellow] {target}"); return True
                    
                    
                    console.print(f"\n\n[bold red][-] Failed to connect to:[bold yellow] {target}"); return False

        


            except Exception as e:
                console.print(f"[bold red]Enumerator Exception Error:[bold yellow] {e}")

 

    @classmethod
    async def _enumeration(cls, client: str) -> list:
        """Service Enumeration"""



        try:

            services = list(client.services) 
            if not services: console.print("[bold red][-] No services found on this device!"); return

            console.print(f"[bold green][*][bold yellow] Found {len(services)} service(s).\n")


            num = 0
            for service in services:
                
                num += 1; table = Table(title=f"Service #{num}", style="bold red",header_style="bold red", border_style="bold purple", title_style="bold green")
                table.add_column("Key", style="bold green")
                table.add_column("Value", style="bold yellow")


                uuid = service.uuid; description = service.description; handle = service.handle
                characteristics = service.characteristics or False


                
                table.add_row("UUID", f"{uuid}"); table.add_row("Description", f"{description}"); table.add_row(f"Handle", f"{handle}"); table.add_row("Char #", f"{len(characteristics)}")
                console.print(table, "")
                


                if not characteristics: continue
                c = len(characteristics)

                for char in characteristics:

                    space = " " * 8
                    c1 = "bold red"; c2 = "bold yellow"; c3 = "bold green"
                    uuid = char.uuid; description = char.description
                    handle = char.handle; properties = char.properties
 

                    console.print(
                        f"{space}[{c3}][+] UUID:[white] {uuid}"
                        f"\n{space}[{c3}][+] Description:[/{c3}] {description}"
                        f"\n{space}[{c3}][+] Handle:[/{c3}] {handle}"
                        f"\n{space}[{c3}][+] Properties:[/{c3}] {','.join(properties)}"                  
                        )
                    
                            
                                                                        
                    if c > 1: lines = '=' * 50; console.print(f'[yellow]{space}{lines}'); c -= 1                    
                    else: print("\n")



        except Exception as e:
            console.print(f"[bold red]Connector Exception Error:[bold yellow] {e}")

    

    @classmethod
    def main(cls):
        """This will run class methods"""

        target = Variables.mac

        if not target: return False
        if not Variables.ble_enumeration: return

        print("\n\n")


        asyncio.run(BLE_Enumerater._connect(target=target))


class BLE_Fuzzer():
    """This class will be responsible for fuzzing ble chars"""


    @classmethod
    async def _connector(cls, target: str, uuid, send, response, f_type):
        """This method will connect and create client"""


        while True:
            try:

                console.print(f"[bold yellow][*] Attempting Connection..."); cls.user = True


                async with BleakClient(target) as client:

                    if client.is_connected:

                        console.print(f"[bold green][+] Successfully Connected to: {target}")


                        # GET UUIDS if uuid == False
                        if uuid == True: uuid = await BLE_Fuzzer._get_uuids(client=client); cls.user = False
                        
                        # FUZZ SERVICES
                        await BLE_Fuzzer._fuzzer(client=client, uuid=uuid, send=send, response=response, f_type=f_type)

                        console.print(f"\n\n[bold red][-] Disconnected from:[bold yellow] {target}"); return True
                    
                    
                    console.print(f"\n\n[bold red][-] Failed to connect to:[bold yellow] {target}"); return False

            


            except Exception as e:
                console.print(f"[bold red]Fuzzer Exception Error:[bold yellow] {e}")
        

    
    @classmethod
    async def _get_uuids(cls, client):
        """This method will be responsible for automatically pulling uuids and chars to then pass them to --> _fuzzer"""


        c_count = 0
        services = list(client.services) 


        if not services: console.print("[bold red][!] No services were found!"); return False
        

        try:

            for service in services:

                service_uuid = service.uuid; description = service.description; handle = service.handle; characteristics = service.characteristics or False

                if not characteristics: continue
                chars = []


                for character in characteristics:
                
    
                    uuid = character.uuid; description = character.description; handle = character.handle; properties = character.properties
                    hi = (uuid, properties); chars.append(hi); c_count+= 1
                    print(hi)
                    console.print(f"[bold green][*][bold yellow] Found {len(services)} service(s) & {c_count} Characteristic(s)).\n"); return chars



        
        except Exception as e:
            console.print(f"[bold red]Exception Error:[bold yellow] {e}")
        

        
    @classmethod
    async def _fuzzer(cls, client, uuid: any, send, response, f_type: int):
        """Lets get to fuzzing"""


        t = 100000000

        payloads = [
            b'\x01\xA0',
            b'\x01\x01',
            b'\x01\xFF',
            b'\xA0\x01',
            b'\xAA\x55\x01\x00\x00',
            b'\x01\x03\x00\x00\x00',
            b'\xFF'*5,
            b'\x00'*5,
        ]

        console.print(f"[bold green][+] Fuzz Type:[/bold green] {f_type}")


        def noty(uuid, char):
            """This will be a callback for notifications"""

            console.print(f"[bold green][*] UUID:[/bold green] {uuid} -> {char}")
            
            #await client.pair()
            #await client.start_notify(char_specifier="00000002-0000-1001-8001-00805f9b07d0", callback=noty)
        

        valid_uuids = []; raw = send.split(','); send = [s.strip() for s in raw if s.strip()] 
        

        if not cls.user:

            if "all" not in send:

                for s in send:
                    for id in uuid:
                        identify = id[0]; properties = id[1]
                        if s in properties: 
                            console.print(f"[bold yellow][!][/bold yellow] {s} --> {properties} --> {identify}")
                            valid_uuids.append(identify)
                

            
            else: 
                print(uuid)
                
                for id in uuid:
                    identify = id[0]; properties = id[1] 
                    console.print(f"[bold yellow][!][/bold yellow] all --> {properties} --> {identify}")
                    valid_uuids.append(identify) 

            

            console.print(f"[bold red][+] Fuzzing[/bold red][bold yellow] -->[/bold yellow] {valid_uuids}\n")


        elif cls.user: console.print(f"[bold red][+] Fuzzing[/bold red][bold yellow] -->[/bold yellow] {uuid}\n"); valid_uuids.append(uuid) 



        try:

            if f_type == 1:

                for p in payloads:
                    for id in valid_uuids:
                        
                        await client.write_gatt_char(char_specifier=str(id).strip(), data=p, response=response); t -= 1
                        console.print(f"[bold red][*] Fuzzing:[cyan] {p.hex()}")
            
            elif f_type == 2:

                while t > 0:
                    for id in valid_uuids:
                        for payload in payloads:
                        
                            payload = os.urandom(random.randint(1,30))
                            await client.write_gatt_char(char_specifier=str(id).strip(), data=payload, response=response); t -= 1
                            console.print(f"[bold red][*] Fuzzing:[cyan] {payload}")
                
                        #await asyncio.sleep(1)

        except Exception as e:
            console.print(f"[bold red]Fuzzer Exception Error:[bold yellow] {e}")



    @classmethod
    def main(cls):
        """Class starts from here"""

        target = Variables.mac
        uuid = Variables.fuzz if Variables.fuzz else Variables.fuzz_u
        send = Variables.send
        response = Variables.response
        f_type = Variables.f_type

        if not target: return False
        if not Variables.ble_fuzzer: return False


        if send not in ["notify", "read", "write", "all"]:
            console.print("--send inputs not valid, try: write, read, notify, all")
            return False

        print("")
        asyncio.run(BLE_Fuzzer._connector(target=target, uuid=uuid, send=send, response=response, f_type=f_type))
        

class BLE_Connection_Spam():
    """This kik"""        


    
    @classmethod
    async def _connection_spam(cls, target, pair):
        """Rapidly connect and disconnect from target"""


        active = True
        time_all = 0
        time_average = 0
        connections = 0
        errors = 0
        client = BleakClient(address_or_ble_device=target, timeout=10)
        panel = Panel(renderable=f"Average TTC:  Errors: ", title="Connection Stats",style="bold cyan", expand=False)

        c1 = "bold yellow"
        c2 = "bold green"


        console.print(f"[bold yellow][*] Attempting Connection..."); print("TTC == Time to connect")

        
        try:
            with Live(panel, console=console, refresh_per_second=4):
                while active:
                    time_start = time.time()
                    if connections != 0: time_average = time_all / connections
                    try:

                        panel.renderable = f"[{c2}]Average TTC:[{c1}] {time_average:.2f}  -  [{c2}]Errors:[{c1}] {errors}"
                                    
                        await client.connect(); time_took = time.time() - time_start; time_all += time_took
                        if pair: await client.pair(); console.print("\n[bold red][!] Successfully Paired!")
                    # await asyncio.sleep(0.1)
                        await client.disconnect(); console.print("\n[bold red][!] Gracefully Disconnected")
                        
                        console.print(f"[bold red][*][bold yellow] Connection #{connections} - TTC: {time_took:.2f} seconds"); connections += 1


                    except KeyboardInterrupt: console.print("[bold yellow][!] Exiting..."); exit()


                    except Exception as e:
                        console.print(f"[bold red]Connection_Spam Exception Error:[bold yellow] {e}")
                        await client.disconnect(); await asyncio.sleep(0.1); errors += 1
        
        
        except KeyboardInterrupt: console.print("[bold yellow][!] Exiting..."); exit()


    @classmethod
    def main(cls):
        """This method will control class logic"""

        target = Variables.mac
        pair   = Variables.pair
        if not target: return False 
        if not Variables.ble_connection_spam: return False


        print("")
        asyncio.run(BLE_Connection_Spam._connection_spam(target=target, pair=pair))

                


if __name__ == "__main__":
    target = BLE_Sniffer.main()
    BLE_Enumerater.main(target=target)



c_code = '''
#include <stdio.h>

int main() {
    printf("Hello World from C!\n");
    return 0;
}
'''