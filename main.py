

import sys 
import logging 
import argparse 
from pathlib import Path 

from config import setup_logging ,DOWNLOAD_FOLDER ,API_ENABLED ,VERSION 
from gui import VideoDownloaderGUI 

def main ():

    setup_logging ()

    parser =argparse .ArgumentParser (
    description =f"Descargador de Videos Pro v{VERSION } - Sistema avanzado de descarga de videos"
    )

    parser .add_argument (
    '--mode',
    choices =['gui','api','cli'],
    default ='gui',
    help ='Modo de operación (predeterminado: gui)'
    )

    parser .add_argument (
    '--url',
    type =str ,
    help ='URL del video a descargar (modo CLI)'
    )

    parser .add_argument (
    '--output',
    type =str ,
    default =str (DOWNLOAD_FOLDER ),
    help ='Carpeta de salida'
    )

    parser .add_argument (
    '--api-host',
    type =str ,
    default ='127.0.0.1',
    help ='Host para API REST'
    )

    parser .add_argument (
    '--api-port',
    type =int ,
    default =8000 ,
    help ='Puerto para API REST'
    )

    args =parser .parse_args ()

    logging .info (f"🚀 Descargador de Videos Pro v{VERSION }")
    logging .info (f"📁 Carpeta de descargas: {DOWNLOAD_FOLDER }")
    logging .info (f"⚙️  Modo: {args .mode .upper ()}")


    Path (args .output ).mkdir (parents =True ,exist_ok =True )

    try :
        if args .mode =='gui':

            app =VideoDownloaderGUI ()
            app .run ()

        elif args .mode =='api':

            if not API_ENABLED :
                logging .warning ("API no habilitada en config. Activando...")

            from api import start_api_server 
            start_api_server (args .api_host ,args .api_port )

        elif args .mode =='cli':

            if not args .url :
                logging .error ("Se requiere --url en modo CLI")
                sys .exit (1 )

            from downloader import AdvancedDownloader 

            downloader =AdvancedDownloader ()
            video ={
            'url':args .url ,
            'title':'Video CLI',
            'format':'mp4',
            'use_ytdlp':True 
            }

            logging .info (f"📥 Descargando: {args .url }")
            success =downloader .download_single (video ,Path (args .output ))

            if success :
                logging .info ("✅ Descarga completada")
                sys .exit (0 )
            else :
                logging .error ("❌ Descarga fallida")
                sys .exit (1 )

    except KeyboardInterrupt :
        logging .info ("\n⚠️  Interrumpido por usuario")
        sys .exit (0 )

    except Exception as e :
        logging .critical (f"❌ Error crítico: {e }",exc_info =True )
        sys .exit (1 )

if __name__ =="__main__":
    main ()