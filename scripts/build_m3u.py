import re
import urllib.request

STREAMS_M3U_URL = "https://raw.githubusercontent.com/iptv-org/iptv/refs/heads/master/streams/it.m3u"
EPG_XMLTV_URL = "https://epgshare01.online/epgshare01/epg_ripper_IT1.xml.gz"

RAI_LOGO = "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/3-rai3hd.png"
RAI3_FALLBACK_URL = "https://raitre3-live.akamaized.net/hls/live/2018002/raitre3/raitre3/playlist.m3u8"

# Se True, accoda in fondo anche gli stream di iptv-org non presenti in BASE_CHANNELS
INCLUDE_EXTRA_IPTV_ORG = False

# Lista base con ordinamento LCN, tvg-id, loghi e URL di riferimento
BASE_CHANNELS = [
    {"chno": "1", "tvg_id": "Rai.1.HD..101.it", "tvg_name": "Rai 1 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/1-rai1hd.png", "title": "Rai 1 HD", "url": "http://102.129.186.182:81/rai1/index.m3u8", "group": "Nazionali"},
    {"chno": "2", "tvg_id": "Rai.2.HD..102.it", "tvg_name": "Rai 2 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/2-rai2hd.png", "title": "Rai 2 HD", "url": "https://raidue3-live.akamaized.net/hls/live/2017983/raidue3/raidue3/playlist.m3u8", "group": "Nazionali"},
    {"chno": "3", "tvg_id": "Rai.3.HD..103.it", "tvg_name": "Rai 3 HD", "logo": RAI_LOGO, "title": "Rai 3 HD", "url": "https://raitre3-live.akamaized.net/hls/live/2018002/raitre3/raitre3/playlist.m3u8", "group": "Nazionali"},
    {"chno": "4", "tvg_id": "Rete.4.it", "tvg_name": "Rete 4 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/4-rete4hd.png", "title": "Rete 4 HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-r4/r4-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "5", "tvg_id": "Canale.5.it", "tvg_name": "Canale 5 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/5-canale5hd.png", "title": "Canale 5 HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-c5/c5-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "6", "tvg_id": "Italia.1.it", "tvg_name": "Italia 1 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/6-italia1hd.png", "title": "Italia 1 HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-i1/i1-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "7", "tvg_id": "LA7.HD.it", "tvg_name": "LA7 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/7-la7hd.png", "title": "LA7 HD", "url": "https://d15umi5iaezxgx.cloudfront.net/HBBTV/LA7/DASH/Live.mpd", "group": "Nazionali"},
    {"chno": "8", "tvg_id": "TV8.HD.it", "tvg_name": "TV8 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/8-tv8hd.png", "title": "TV8 HD", "url": "https://hlslive-web-gcdn-skycdn-it.akamaized.net/TACT/11223/tv8web/master.m3u8?hdnts=st=1764666351~exp=1829466206~acl=/*~hmac=b0e9165b6c55027903ad103c8219f363d8765eb300c0d9a339e9767fc3509556", "group": "Nazionali"},
    {"chno": "9", "tvg_id": "Nove.it", "tvg_name": "NOVE HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/9-novehd.png", "title": "NOVE HD", "url": "https://streaming.aurora.enhanced.live/live/mpc/enl0eG1mLmVncmVzcy5mZDJ2eHI=/out/v1/IT_SIMULCAST/NOVE/CMAF/index.m3u8", "group": "Nazionali"},
    {"chno": "10", "tvg_id": "Video Calabria HD", "tvg_name": "Video Calabria HD", "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/9/9a/Video_Calabria_logo.svg/960px-Video_Calabria_logo.svg.png", "title": "Video Calabria HD", "url": "https://a8a02dd9a49a4fc9810743615c65ab73.msvdn.net/live/S76734991/i6NeNqLYaspb/playlist.m3u8", "group": "Calabria"},
    {"chno": "11", "tvg_id": "", "tvg_name": "LaC", "logo": "https://upload.wikimedia.org/wikipedia/commons/thumb/d/dc/LaC_TV_-_Logo_2021.svg/1920px-LaC_TV_-_Logo_2021.svg.png", "title": "LaC", "url": "https://f5842579ff984c1c98d63b8d789673eb.msvdn.net/live/S47282891/JWjL3xqPf4bX/playlist.m3u8", "group": "Calabria"},
    {"chno": "12", "tvg_id": "TEN", "tvg_name": "TEN", "logo": "https://channels.zappr.stream/logos/it/optimized/teleuropanetwork.webp", "title": "TEN", "url": "https://streamcdnr9-7640f9b3494e4d1fb307f886e3b60402.msvdn.net/live/S41081260/ohLhSxDNpDNC/playlist.m3u8", "group": "Calabria"},
    {"chno": "13", "tvg_id": "", "tvg_name": "Calabria TV", "logo": "https://channels.zappr.stream/logos/it/optimized/calabriatv.webp", "title": "Calabria TV", "url": "https://64b16f23efbee.streamlock.net/calabriatv/calabriatv/playlist.m3u8", "group": "Calabria"},
    {"chno": "14", "tvg_id": "", "tvg_name": "RTI Calabria", "logo": "https://channels.zappr.stream/logos/it/optimized/rticalabria.webp", "title": "RTI Calabria", "url": "https://stream.ets-sistemi.it:2020/hls/rticalabria/rticalabria.m3u8", "group": "Calabria"},
    {"chno": "15", "tvg_id": "Esperia TV", "tvg_name": "Esperia TV", "logo": "https://channels.zappr.stream/logos/it/optimized/esperiatv.webp", "title": "Esperia TV", "url": "https://59d7d6f47d7fc.streamlock.net/esperiatv/esperiatv/playlist.m3u8", "group": "Calabria"},
    {"chno": "16", "tvg_id": "", "tvg_name": "Telespazio TV", "logo": "https://channels.zappr.stream/logos/it/optimized/telespaziotv.webp", "title": "Telespazio TV", "url": "https://64b16f23efbee.streamlock.net/telespaziotv-clone/telespaziotv-clone/playlist.m3u8", "group": "Calabria"},
    {"chno": "17", "tvg_id": "", "tvg_name": "LaC On Air", "logo": "https://static.mytuner.mobi/media/tvos_radios/677/lac-radio.1e075322.png", "title": "LaC On Air", "url": "https://f5842579ff984c1c98d63b8d789673eb.msvdn.net/live/100197/SOrBDPy/playlist.m3u8", "group": "Calabria"},
    {"chno": "18", "tvg_id": "", "tvg_name": "Tele A1", "logo": "https://channels.zappr.stream/logos/it/optimized/telea1.webp", "title": "Tele A1", "url": "https://stream.ets-sistemi.it:2020/hls/telea1-live/telea1-live.m3u8", "group": "Calabria"},
    {"chno": "19", "tvg_id": "", "tvg_name": "Tele Dehon", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/19-teledehon.png", "title": "Tele Dehon", "url": "https://64b16f23efbee.streamlock.net/teledehonapp/ngrp:teledehonapp_all/chunklist_w1091805831_b3131072.m3u8", "group": "Nazionali"},
    {"chno": "20", "tvg_id": "20.it", "tvg_name": "20Mediaset HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/20-20hd.png", "title": "20Mediaset HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-lb/lb-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "21", "tvg_id": "Rai.4..5021.it", "tvg_name": "Rai 4 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/21-rai4hd.png", "title": "Rai 4 HD", "url": "https://raiquattro3-live.akamaized.net/hls/live/2018003/raiquattro3/raiquattro3/playlist.m3u8", "group": "Nazionali"},
    {"chno": "22", "tvg_id": "Iris.it", "tvg_name": "Iris HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/22-irishd.png", "title": "Iris HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-ki/ki-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "23", "tvg_id": "Rai.5..5023.it", "tvg_name": "Rai 5 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/23-rai5hd.png", "title": "Rai 5 HD", "url": "http://team-tv.co:81/rai5/index.m3u8", "group": "Nazionali"},
    {"chno": "24", "tvg_id": "Rai.Movie..5024.it", "tvg_name": "Rai Movie HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/24-raimoviehd.png", "title": "Rai Movie HD", "url": "https://raimovie3-live.akamaized.net/hls/live/2018010/raimovie3/raimovie3/playlist.m3u8", "group": "Nazionali"},
    {"chno": "25", "tvg_id": "Rai.Premium..5025.it", "tvg_name": "Rai Premium HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/25-raipremiumhd.png", "title": "Rai Premium HD", "url": "https://raipremium1-push.cdn.netrw.it/@syna-token=st=1795302172~hmac=1d9f6ca2539d70fcde1d27f515c7fa7391df00f1b3d1551af1d9de30292468f8/rai/hls-enc/premium/raipremium_2400/chunklist.m3u8", "group": "Nazionali"},
    {"chno": "26", "tvg_id": "cielo.it", "tvg_name": "Cielo HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/26-cielohd.png", "title": "Cielo HD", "url": "https://hlslive-web-gcdn-skycdn-it.akamaized.net/TACT/11219/cieloweb/master.m3u8?hdnts=st=1764666351~exp=1829466206~acl=/*~hmac=b0e9165b6c55027903ad103c8219f363d8765eb300c0d9a339e9767fc3509556", "group": "Nazionali"},
    {"chno": "27", "tvg_id": "27.Twentyseven.it", "tvg_name": "27Twentyseven HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/27-27hd.png", "title": "27Twentyseven HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-ts/ts-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "28", "tvg_id": "", "tvg_name": "TV2000", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/28-tv2000.png", "title": "TV2000", "url": "https://hls-live-tv2000.akamaized.net/hls/live/2028510/tv2000/master.m3u8", "group": "Nazionali"},
    {"chno": "29", "tvg_id": "LA7.CINEMA.it", "tvg_name": "LA7 Cinema", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/29-la7cinema.png", "title": "LA7 Cinema", "url": "https://d15umi5iaezxgx.cloudfront.net/HBBTV/LA7D/DASH/Live.mpd", "group": "Nazionali"},
    {"chno": "30", "tvg_id": "La.5.it", "tvg_name": "La5 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/30-la5hd.png", "title": "La5 HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-ka/ka-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "31", "tvg_id": "Real.Time.it", "tvg_name": "Real Time HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/31-realtimehd.png", "title": "Real Time HD", "url": "http://102.129.186.182:81/realtime/index.m3u8", "group": "Nazionali"},
    {"chno": "32", "tvg_id": "QVC.it", "tvg_name": "QVC HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/32-qvc.png", "title": "QVC HD", "url": "https://qrg.akamaized.net/hls/live/2017383/lsqvc1it/master.m3u8", "group": "Nazionali"},
    {"chno": "33", "tvg_id": "Food.Network.it", "tvg_name": "Food Network HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/33-foodnetworkhd.png", "title": "Food Network HD", "url": "https://streaming.aurora.enhanced.live/live/mtc/v1/master/4594282f9c99190a14f881551cd1d8ffe4b4b70e/IT_WEB/index.m3u8?playerParams.channel=foodnetwork&playerParams.caid=foodnetwork&playerParams.slate=foodnetwork&playerParams.transcodeprofile=hls&manifest.mt=7714a87e43154eab82078e593a90ff3f&manifest.token=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpYXQiOjE3ODE2MzI5OTgsIm5iZiI6MTc4MTYzMjk5OCwiZXhwIjoxNzgxNjMzMzU4LCJjb3VudHJ5Q29kZSI6Iml0IiwidWlwIjoiMTMwLjI1LjIwLjE3NiJ9.CnMetZXXdruuAJQ3pt7H7knOUYQnuGiBYELJezZqi1E", "group": "Nazionali"},
    {"chno": "34", "tvg_id": "Cine34.it", "tvg_name": "Cine34 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/34-cine34hd.png", "title": "Cine34 HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-b6/b6-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "35", "tvg_id": "Focus.it", "tvg_name": "FOCUS HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/35-focushd.png", "title": "FOCUS HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-fu/fu-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "36", "tvg_id": "RTL.102.5.HD.it", "tvg_name": "RTL 102.5", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/36-rtl1025.png", "title": "RTL 102.5", "url": "https://dd782ed59e2a4e86aabf6fc508674b59.msvdn.net/live/S97044836/tbbP8T1ZRPBL/playlist_video.m3u8", "group": "Nazionali"},
    {"chno": "37", "tvg_id": "Discovery.Channel.it", "tvg_name": "Discovery", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/37-discovery.png", "title": "Discovery", "url": "https://streaming.aurora.enhanced.live/live/mpc/enl0eG1mLmVncmVzcy5mZDJ2eHI=/out/v1/IT_SIMULCAST/DISCOVERYCHANNEL/CMAF/index.m3u8", "group": "Nazionali"},
    {"chno": "38", "tvg_id": "Giallo.TV.it", "tvg_name": "Giallo", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/38-giallohd.png", "title": "Giallo", "url": "https://streaming.aurora.enhanced.live/live/mpc/enl0eG1mLmVncmVzcy5mZDJ2eHI=/out/v1/IT_SIMULCAST/GIALLO/CMAF/index.m3u8", "group": "Nazionali"},
    {"chno": "39", "tvg_id": "Top.Crime.it", "tvg_name": "Top Crime HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/39-topcrimehd.png", "title": "Top Crime HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-lt/lt-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "40", "tvg_id": "Boing.it", "tvg_name": "Boing HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/40-boing.png", "title": "Boing HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-kb/kb-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "41", "tvg_id": "K2.it", "tvg_name": "K2", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/41-k2.png", "title": "K2", "url": "https://dplus-sport-av-live.akamai.prod-live.h264.io/primary/live/use1/a6b_CiwzNjZhN2QwMS03OGY4LTU2OGItYTQyOS01NGRjYzVmNmExZDYtdXMtZWFzdBINYm9sdC1nbG8tcHJvZBoTEhFwYWNrYWdlci1tcDQtY2VuYw/hdntl=exp=1781689671~acl=/primary/live/use1/a6b_CiwzNjZhN2QwMS03OGY4LTU2OGItYTQyOS01NGRjYzVmNmExZDYtdXMtZWFzdBINYm9sdC1nbG8tcHJvZBoTEhFwYWNrYWdlci1tcDQtY2VuYw/*~data=hdntl~hmac=7c05e8bdcd298d7fc99943809963dd3159678a636ded9a68a8f748979aa7882a/main.mpd?aws.manifestfilter=audio_codec:AACH;video_codec:h264;video_dynamic_range:sdr;video_height:1-1080&hdnts=exp=1781689671~acl=/primary/live/use1/a6b_CiwzNjZhN2QwMS03OGY4LTU2OGItYTQyOS01NGRjYzVmNmExZDYtdXMtZWFzdBINYm9sdC1nbG8tcHJvZBoTEhFwYWNrYWdlci1tcDQtY2VuYw/main.mpd%3Faws.manifestfilter%3Daudio_codec%3AAACH%3Bvideo_codec%3Ah264%3Bvideo_dynamic_range%3Asdr%3Bvideo_height%3A1-1080*~hmac=22d7672265acf77f77fcf869cddcc080337738630b749775098b74cf92b2a5b3", "group": "Nazionali"},
    {"chno": "42", "tvg_id": "RaiGulp.it", "tvg_name": "Rai Gulp HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/42-raigulphd.png", "title": "Rai Gulp HD", "url": "https://raigulp1-live.akamaized.net/hls/live/598332/raigulp1/raigulp1/playlist_ma.m3u8?hdnea=st=1781641762~exp=1781641912~acl=/*~hmac=be162d86de9e1538647b5860ca3cc7521807a3db1dddda3cf13e76b82a212672", "group": "Nazionali"},
    {"chno": "43", "tvg_id": "RaiYoyo.it", "tvg_name": "Rai Yoyo HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/43-raiyoyohd.png", "title": "Rai Yoyo HD", "url": "https://mediapolis.rai.it/relinker/relinkerServlet.htm?cont=746899&output=7&forceUserAgent=raiplayappletv", "group": "Nazionali"},
    {"chno": "44", "tvg_id": "Frisbee.it", "tvg_name": "Frisbee", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/44-frisbee.png", "title": "Frisbee", "url": "https://d6m7lubks416z.cloudfront.net/v1/master/3722c60a815c199d9c0ef36c5b73da68a62b09d1/cc-zmbstsedxme9s/Frisbee_IT.m3u8", "group": "Nazionali"},
    {"chno": "45", "tvg_id": "BoingPlus.it", "tvg_name": "Boing Plus", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/45-boingplus.png", "title": "Boing Plus", "url": "https://smplu.link/xN1ckuz-BoingPlus.m3u8", "group": "Nazionali"},
    {"chno": "46", "tvg_id": "Cartoonito.it", "tvg_name": "Cartoonito HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/46-cartoonito.png", "title": "Cartoonito HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-la/la-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "47", "tvg_id": "Super.it", "tvg_name": "Super!", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/47-super.png", "title": "Super!", "url": "https://495c5a85d9074f29acffeaea9e0215eb.msvdn.net/super/super_main/super_main_hbbtv/playlist.m3u8", "group": "Nazionali"},
    {"chno": "48", "tvg_id": "RaiNews24.it", "tvg_name": "Rai News 24 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/48-rainews24hd.png", "title": "Rai News 24 HD", "url": "https://d3k8wzt41aflvx.cloudfront.net/RAINEWS24/Live.m3u8", "group": "Nazionali"},
    {"chno": "49", "tvg_id": "Italia.2.it", "tvg_name": "Italia 2 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/49-italia2hd.png", "title": "Italia 2 HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-i2/i2-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "50", "tvg_id": "Sky.TG24.it", "tvg_name": "Sky TG24", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/50-skytg24.png", "title": "Sky TG24", "url": "https://hlslive-web-gcdn-skycdn-it.akamaized.net/TACT/12221/web/master.m3u8?hdnts=st=1764666351~exp=1829466206~acl=/*~hmac=b0e9165b6c55027903ad103c8219f363d8765eb300c0d9a339e9767fc3509556", "group": "Nazionali"},
    {"chno": "51", "tvg_id": "TGCom.it", "tvg_name": "TGCOM 24 HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/51-tgcom24hd.png", "title": "TGCOM 24 HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-kf/kf-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "52", "tvg_id": "DMAX.it", "tvg_name": "DMAX", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/52-dmaxhd.png", "title": "DMAX", "url": "https://streaming.aurora.enhanced.live/live/mpc/enl0eG1mLmVncmVzcy5mZDJ2eHI=/out/v1/IT_SIMULCAST/DMAX/CMAF/index.m3u8", "group": "Nazionali"},
    {"chno": "53", "tvg_id": "", "tvg_name": "Italia 53", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/53-italia53.png", "title": "Italia 53", "url": "https://liveac115b.b-cdn.net/canale3.smil/chunklist_b1100000.m3u8", "group": "Nazionali"},
    {"chno": "54", "tvg_id": "Rai.Storia..5054.it", "tvg_name": "Rai Storia HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/54-raistoriahd.png", "title": "Rai Storia HD", "url": "http://102.129.186.182:81/raistoria/index.m3u8", "group": "Nazionali"},
    {"chno": "55", "tvg_id": "Mediaset.Extra.it", "tvg_name": "Mediaset Extra HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/55-mediasetextrahd.png", "title": "Mediaset Extra HD", "url": "https://live03-col.msf.cdn.mediaset.net/live/ch-kq/kq-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "56", "tvg_id": "HGTV.it", "tvg_name": "Home&Garden", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/56-hgtv.png", "title": "HGTV - Home&Garden", "url": "https://streaming.aurora.enhanced.live/live/mpc/enl0eG1mLmVncmVzcy5mZDJ2eHI=/out/v1/IT_SIMULCAST/HGTV/CMAF/index.m3u8", "group": "Nazionali"},
    {"chno": "57", "tvg_id": "Italiana.5057.it", "tvg_name": "Italiana HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/57-raiscuolahd.png", "title": "Italiana HD", "url": "https://d3k8wzt41aflvx.cloudfront.net/RAIScuola/Live.m3u8", "group": "Nazionali"},
    {"chno": "58", "tvg_id": "RAI.Sport...227.it", "tvg_name": "Rai Sport HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/58-raisporthd.png", "title": "Rai Sport HD", "url": "https://mediapolis.rai.it/relinker/relinkerServlet.htm?cont=358025&output=7&forceUserAgent=raiplayappletv", "group": "Nazionali"},
    {"chno": "59", "tvg_id": "Motor.Trend.it", "tvg_name": "Discovery Turbo", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/59-discoveryturbo.png", "title": "Discovery Turbo", "url": "https://streaming.aurora.enhanced.live/live/mpc/enl0eG1mLmVncmVzcy5mZDJ2eHI=/out/v1/IT_SIMULCAST/TURBO/CMAF/index.m3u8", "group": "Nazionali"},
    {"chno": "60", "tvg_id": "Sportitalia.it", "tvg_name": "Sportitalia HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/60-sportitalia.png", "title": "Sportitalia HD", "url": "https://sportsitalia-samsungitaly.amagi.tv/playlist.m3u8", "group": "Nazionali"},
    {"chno": "61", "tvg_id": "", "tvg_name": "il61", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/61-il61.png", "title": "il61", "url": "https://5a1178b42cc03.streamlock.net/travel/travel/chunklist_w2126077193.m3u8", "group": "Nazionali"},
    {"chno": "62", "tvg_id": "", "tvg_name": "Donna TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/62-donnatv.png", "title": "Donna TV", "url": "https://5a1178b42cc03.streamlock.net/donnatv/donnatv/chunklist_w1420973156.m3u8", "group": "Nazionali"},
    {"chno": "63", "tvg_id": "", "tvg_name": "Canale 63", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/63-cs24.png", "title": "Canale 63", "url": "https://smplu.link/xN1ckuz-Canale63.m3u8", "group": "Nazionali"},
    {"chno": "64", "tvg_id": "SuperTennis.HD.it", "tvg_name": "SuperTennis", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/64-supertennis.png", "title": "SuperTennis", "url": "https://live-embed.supertennix.hiway.media/restreamer/supertennix_client/gpu-a-c0-16/restreamer/outgest/aa3673f1-e178-44a9-a947-ef41db73211a/manifest.m3u8", "group": "Nazionali"},
    {"chno": "65", "tvg_id": "", "tvg_name": "Alma TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/65-almatv.png", "title": "Alma TV", "url": "https://5f11919dca3bd.streamlock.net/almatv/almatv/playlist.m3u8", "group": "Nazionali"},
    {"chno": "66", "tvg_id": "Radio.105.it", "tvg_name": "Radio 105 TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/66-radio105.png", "title": "Radio 105 TV", "url": "https://live03-col.msr.cdn.mediaset.net/live/ch-ec/ec-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "67", "tvg_id": "R101tv.it", "tvg_name": "R101 TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/67-r101.png", "title": "R101 TV", "url": "https://live03-col.msr.cdn.mediaset.net/live/ch-er/er-clr.isml/manifest.mpd", "group": "Nazionali"},
    {"chno": "68", "tvg_id": "", "tvg_name": "Bom Channel", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/68-bomchannel.png", "title": "Bom Channel", "url": "https://5f22d76e220e1.streamlock.net/canale6/canale6/playlist.m3u8", "group": "Nazionali"},
    {"chno": "69", "tvg_id": "Deejay.TV.it", "tvg_name": "Deejay TV HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/69-deejay.png", "title": "Deejay TV HD", "url": "https://4c4b867c89244861ac216426883d1ad0.msvdn.net/live/S85984808/sMO0tz9Sr2Rk/playlist.m3u8", "group": "Nazionali"},
    {"chno": "70", "tvg_id": "Radio.Italia.TV.HD.it", "tvg_name": "RadioItaliaTV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/70-radioitalia.png", "title": "RadioItaliaTV", "url": "https://radioitaliatv.akamaized.net/hls/live/2093117/RadioitaliaTV/master.m3u8", "group": "Nazionali"},
    {"chno": "71", "tvg_id": "", "tvg_name": "RSI La 1", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/71-rsila1.png", "title": "RSI La 1", "url": "https://viamotionhsi.netplus.ch/live/eds/rsila1hd/browser-dash/rsila1hd.mpd", "group": "Nazionali"},
    {"chno": "72", "tvg_id": "", "tvg_name": "RSI La 2", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/72-rsila2.png", "title": "RSI La 2", "url": "https://viamotionhsi.netplus.ch/live/eds/rsila2hd/browser-dash/rsila2hd.mpd", "group": "Nazionali"},
    {"chno": "101", "tvg_id": "", "tvg_name": "Rai 4K", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/101-rai4K.png", "title": "Rai 4K", "url": "https://raievent10-elem-live.akamaized.net/hls/live/619189/raievent10/raievent10/playlist.m3u8", "group": "Nazionali"},
    {"chno": "102", "tvg_id": "", "tvg_name": "FIFA+", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/102-fifa.png", "title": "FIFA+", "url": "https://5d95f7d7.wurl.com/master/f36d25e7e52f1ba8d7e56eb859c636563214f541/UmFrdXRlblRWLWl0X0ZJRkFQbHVzSXRhbGlhbl9ITFM/playlist.m3u8", "group": "Nazionali"},
    {"chno": "103", "tvg_id": "", "tvg_name": "Radio TV Serie A", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/103-radiotvseriea.png", "title": "Radio TV Serie A", "url": "https://livesg.seriea.hiway.media/restreamer/seriea_client/gpu-a-c0-8/restreamer/outgest/84d19a87-f82f-4aa2-80cd-2ab1105eac79/manifest.m3u8", "group": "Nazionali"},
    {"chno": "158", "tvg_id": "", "tvg_name": "Radio Kiss Kiss TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/158-kisskiss.png", "title": "Radio Kiss Kiss TV", "url": "https://kk.fluid.stream/KKMulti/smil:KissKissTV.smil/playlist.m3u8", "group": "Nazionali"},
    {"chno": "202", "tvg_id": "", "tvg_name": "Rai Radio 2 Visual", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/202-rairadio2.png", "title": "Rai Radio 2 Visual", "url": "https://visualradiodue3-live.akamaized.net/hls/live/2034078/visualradiodue3/visualradiodue3/playlist.m3u8", "group": "Nazionali"},
    {"chno": "236", "tvg_id": "", "tvg_name": "MAN-GA", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/236-manga.png", "title": "MAN-GA", "url": "https://streamcdnr9-c65b9e710bde44819015af98e72cd7ab.msvdn.net/live/S93572876/aILSQPYFY3pF/manifest.mpd", "group": "Nazionali"},
    {"chno": "257", "tvg_id": "Gambero.Rosso.HD.it", "tvg_name": "Gambero Rosso", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/257-gamberorosso.png", "title": "Gambero Rosso", "url": "https://smplu.link/xN1ckuz-GamberoRosso.m3u8", "group": "Nazionali"},
    {"chno": "258", "tvg_id": "RADIOFRECCIA.HD.it", "tvg_name": "RadioFreccia", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/258-radiofreccia.png", "title": "RadioFreccia", "url": "https://dd782ed59e2a4e86aabf6fc508674b59.msvdn.net/live/S3160845/0tuSetc8UFkF/playlist_video.m3u8", "group": "Nazionali"},
    {"chno": "263", "tvg_id": "", "tvg_name": "Virgin Radio", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/263-virginradio.png", "title": "Virgin Radio", "url": "https://live03-seg.msr.cdn.mediaset.net/live/ch-ew/ew-clr.isml/manifest_hr.mpd", "group": "Nazionali"},
    {"chno": "265", "tvg_id": "", "tvg_name": "RDS Social TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/265-rdssocialtv.png", "title": "RDS Social TV", "url": "https://stream.rdstv.radio/index.m3u8", "group": "Nazionali"},
    {"chno": "266", "tvg_id": "", "tvg_name": "Radio Zeta", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/266-radiozeta.png", "title": "Radio Zeta", "url": "https://dd782ed59e2a4e86aabf6fc508674b59.msvdn.net/live/S9346184/XEx1LqlYbNic/playlist_video.m3u8", "group": "Nazionali"},
    {"chno": "401", "tvg_id": "Euronews.IT", "tvg_name": "Euronews IT", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/401-euronewsit.png", "title": "Euronews IT", "url": "https://cdn-euronews.akamaized.net/live/eds/euronews-it/25085/euronews-it.m3u8", "group": "Nazionali"},
    {"chno": "402", "tvg_id": "ACI.Sport.TV.HD.it", "tvg_name": "ACI Sport TV HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/402-acisporttvhd.png", "title": "ACI Sport TV HD", "url": "https://webstream.multistream.it/memfs/e2cb3629-c1a2-495b-b43a-9eb386f04ed8_output_0.m3u8", "group": "Nazionali"},
    {"chno": "403", "tvg_id": "", "tvg_name": "BBC Top Gear Italy", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/403-bbctopgear.png", "title": "BBC Top Gear Italy", "url": "https://amg00793-amg00793c43-rakuten-it-5537.playouts.now.amagi.tv/playlist1080P.m3u8", "group": "Nazionali"},
    {"chno": "404", "tvg_id": "", "tvg_name": "Hell's Kitchen Italy", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/404-hellskitchen.png", "title": "Hell's Kitchen Italy", "url": "https://amg00654-itv-amg00654c20-rakuten-it-3615.playouts.now.amagi.tv/1080p-cc/index.m3u8", "group": "Nazionali"},
    {"chno": "405", "tvg_id": "Solocalcio.it.it", "tvg_name": "Sportitalia Solocalcio HD", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/405-sisolocalciohd.png", "title": "Sportitalia Solocalcio HD", "url": "https://origin-001.streamup.eu/sportitalia/sisolocalcio_abr/playlist.m3u8", "group": "Nazionali"},
    {"chno": "406", "tvg_id": "", "tvg_name": "RaiPlay Sport 1", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/406-raiplaysport1.png", "title": "RaiPlay Sport 1", "url": "https://streamcdnr7-8e7439fdb1694c8da3a0fd63e4dda518.msvdn.net/raiplay4/hls/raiplay4_2400/chunklist.m3u8", "group": "Nazionali"},
    {"chno": "407", "tvg_id": "", "tvg_name": "Italian Fishing TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/407-italianfishingtv.png", "title": "Italian Fishing TV", "url": "https://fms.premio.link/fishingtv/tracks-v2a1/mono.m3u8", "group": "Nazionali"},
    {"chno": "408", "tvg_id": "", "tvg_name": "Radio Carina TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/408-radiocarinatv.png", "title": "Radio Carina TV", "url": "https://samson.streamerr.co:8081/carinatv/tracks-v1a1/playlist.m3u8", "group": "Nazionali"},
    {"chno": "713", "tvg_id": "", "tvg_name": "Radio Capital TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/713-radiocapital.png", "title": "Radio Capital TV", "url": "https://4c4b867c89244861ac216426883d1ad0.msvdn.net/live/S35394734/Z6U2wGoDYANk/playlist.m3u8", "group": "Nazionali"},
    {"chno": "715", "tvg_id": "", "tvg_name": "M2O TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/715-m2o.png", "title": "M2O TV", "url": "https://4c4b867c89244861ac216426883d1ad0.msvdn.net/live/S62628868/uhdWBlkC1AoO/playlist.m3u8", "group": "Nazionali"},
    {"chno": "772", "tvg_id": "RMC.it", "tvg_name": "Radio Montecarlo TV", "logo": "https://raw.githubusercontent.com/xN1ckuz/OpenIPTVItaly/refs/heads/main/Logos/772-rmc.png", "title": "Radio Montecarlo TV", "url": "https://live03-seg.msr.cdn.mediaset.net/live/ch-bb/bb-clr.isml/manifest_hr.mpd", "group": "Nazionali"},
    # Fascia 800+ Regionali / Rai 3 TGR
    {"chno": "801", "tvg_id": "", "tvg_name": "Rai 3 TGR Valle d'Aosta", "logo": RAI_LOGO, "title": "Rai 3 TGR Valle d'Aosta", "url": "", "group": "Regionali TGR"},
    {"chno": "802", "tvg_id": "", "tvg_name": "Rai 3 TGR Piemonte", "logo": RAI_LOGO, "title": "Rai 3 TGR Piemonte", "url": "", "group": "Regionali TGR"},
    {"chno": "803", "tvg_id": "", "tvg_name": "Rai 3 TGR Lombardia", "logo": RAI_LOGO, "title": "Rai 3 TGR Lombardia", "url": "", "group": "Regionali TGR"},
    {"chno": "804", "tvg_id": "", "tvg_name": "Rai 3 TGR Veneto", "logo": RAI_LOGO, "title": "Rai 3 TGR Veneto", "url": "", "group": "Regionali TGR"},
    {"chno": "805", "tvg_id": "", "tvg_name": "Rai 3 TGR Friuli-Venezia Giulia", "logo": RAI_LOGO, "title": "Rai 3 TGR Friuli-Venezia Giulia", "url": "", "group": "Regionali TGR"},
    {"chno": "806", "tvg_id": "", "tvg_name": "Rai 3 TGR Trentino-Alto Adige", "logo": RAI_LOGO, "title": "Rai 3 TGR Trentino-Alto Adige", "url": "", "group": "Regionali TGR"},
    {"chno": "807", "tvg_id": "", "tvg_name": "Rai 3 TGR Liguria", "logo": RAI_LOGO, "title": "Rai 3 TGR Liguria", "url": "", "group": "Regionali TGR"},
    {"chno": "808", "tvg_id": "", "tvg_name": "Rai 3 TGR Emilia-Romagna", "logo": RAI_LOGO, "title": "Rai 3 TGR Emilia-Romagna", "url": "", "group": "Regionali TGR"},
    {"chno": "809", "tvg_id": "", "tvg_name": "Rai 3 TGR Toscana", "logo": RAI_LOGO, "title": "Rai 3 TGR Toscana", "url": "", "group": "Regionali TGR"},
    {"chno": "810", "tvg_id": "", "tvg_name": "Rai 3 TGR Umbria", "logo": RAI_LOGO, "title": "Rai 3 TGR Umbria", "url": "", "group": "Regionali TGR"},
    {"chno": "811", "tvg_id": "", "tvg_name": "Rai 3 TGR Marche", "logo": RAI_LOGO, "title": "Rai 3 TGR Marche", "url": "", "group": "Regionali TGR"},
    {"chno": "812", "tvg_id": "", "tvg_name": "Rai 3 TGR Lazio", "logo": RAI_LOGO, "title": "Rai 3 TGR Lazio", "url": "", "group": "Regionali TGR"},
    {"chno": "813", "tvg_id": "", "tvg_name": "Rai 3 TGR Abruzzo", "logo": RAI_LOGO, "title": "Rai 3 TGR Abruzzo", "url": "", "group": "Regionali TGR"},
    {"chno": "814", "tvg_id": "", "tvg_name": "Rai 3 TGR Molise", "logo": RAI_LOGO, "title": "Rai 3 TGR Molise", "url": "", "group": "Regionali TGR"},
    {"chno": "815", "tvg_id": "", "tvg_name": "Rai 3 TGR Campania", "logo": RAI_LOGO, "title": "Rai 3 TGR Campania", "url": "", "group": "Regionali TGR"},
    {"chno": "816", "tvg_id": "", "tvg_name": "Rai 3 TGR Puglia", "logo": RAI_LOGO, "title": "Rai 3 TGR Puglia", "url": "", "group": "Regionali TGR"},
    {"chno": "817", "tvg_id": "", "tvg_name": "Rai 3 TGR Calabria", "logo": RAI_LOGO, "title": "Rai 3 TGR Calabria", "url": "", "group": "Regionali TGR"},
    {"chno": "818", "tvg_id": "", "tvg_name": "Rai 3 TGR Basilicata", "logo": RAI_LOGO, "title": "Rai 3 TGR Basilicata", "url": "", "group": "Regionali TGR"},
    {"chno": "819", "tvg_id": "", "tvg_name": "Rai 3 TGR Sardegna", "logo": RAI_LOGO, "title": "Rai 3 TGR Sardegna", "url": "", "group": "Regionali TGR"},
    {"chno": "820", "tvg_id": "", "tvg_name": "Rai 3 TGR Sicilia", "logo": RAI_LOGO, "title": "Rai 3 TGR Sicilia", "url": "", "group": "Regionali TGR"},
]


def norm_key(text: str) -> str:
    if not text:
        return ""
    s = text.lower()
    s = re.sub(r"\b(hd|fhd|uhd|4k|tgr|rai\s*3|canale)\b", " ", s)
    s = re.sub(r"[^a-z0-9]+", "", s)
    return s


def parse_extinf_attrs(extinf_line: str) -> dict:
    attrs = {}
    for m in re.finditer(r'([a-zA-Z0-9_-]+)="([^"]*)"', extinf_line):
        attrs[m.group(1)] = m.group(2)
    comma_idx = extinf_line.rfind(",")
    attrs["title"] = extinf_line[comma_idx + 1 :].strip() if comma_idx != -1 else ""
    return attrs


def fetch_iptv_org_streams(url: str) -> list[dict]:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw_text = resp.read().decode("utf-8", errors="replace")

    entries = []
    current_extinf = None
    for line in raw_text.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF:"):
            current_extinf = line
        elif not line.startswith("#") and current_extinf:
            attrs = parse_extinf_attrs(current_extinf)
            entries.append({
                "tvg_id": attrs.get("tvg-id", ""),
                "tvg_name": attrs.get("tvg-name", ""),
                "logo": attrs.get("tvg-logo", ""),
                "group": attrs.get("group-title", ""),
                "title": attrs.get("title", ""),
                "url": line,
            })
            current_extinf = None
    return entries


def find_match(item: dict, external_entries: list[dict]) -> dict | None:
    target_id = (item.get("tvg_id") or "").strip().lower()
    if target_id:
        for ext in external_entries:
            if (ext.get("tvg_id") or "").strip().lower() == target_id and ext.get("url"):
                return ext

    candidates = [
        norm_key(item.get("tvg_name", "")),
        norm_key(item.get("title", "")),
    ]
    candidates = [c for c in candidates if c]

    for ext in external_entries:
        if not ext.get("url"):
            continue
        ext_keys = {
            norm_key(ext.get("tvg_name", "")),
            norm_key(ext.get("title", "")),
            norm_key(ext.get("tvg_id", "")),
        }
        ext_keys.discard("")
        if any(c in ext_keys for c in candidates):
            return ext

    return None


def format_channel_block(chno: str, tvg_id: str, tvg_name: str, logo: str, group: str, title: str, url: str) -> str:
    id_part = f' tvg-id="{tvg_id}"' if tvg_id else ""
    logo_part = f' tvg-logo="{logo}"' if logo else ""
    group_part = f' group-title="{group}"' if group else ""
    extinf = f'#EXTINF:-1 tvg-chno="{chno}"{id_part} tvg-name="{tvg_name}"{logo_part}{group_part},{title}'
    return "\n".join([
        extinf,
        "#EXTSIZE: Medium",
        "#EXTVLCOPT:http-user-agent=HbbTV/1.6.1",
        url,
    ])


def main() -> None:
    try:
        external_entries = fetch_iptv_org_streams(STREAMS_M3U_URL)
    except Exception as exc:
        print(f"Avviso: impossibile scaricare streams/it.m3u ({exc}), uso solo BASE_CHANNELS.")
        external_entries = []

    blocks = [f'#EXTM3U url-tvg="{EPG_XMLTV_URL}"']
    used_urls = set()

    for item in BASE_CHANNELS:
        matched = find_match(item, external_entries)
        final_url = matched["url"] if (matched and matched.get("url")) else item.get("url", "")
        if not final_url and str(item.get("chno", "")).startswith("8"):
            final_url = RAI3_FALLBACK_URL
        if not final_url:
            continue

        final_logo = item.get("logo") or (matched.get("logo") if matched else "") or ""
        final_tvg_id = item.get("tvg_id") or (matched.get("tvg_id") if matched else "") or ""
        final_tvg_name = item.get("tvg_name") or item.get("title") or "Canale"
        final_title = item.get("title") or final_tvg_name
        final_group = item.get("group") or "Nazionali"

        blocks.append(format_channel_block(
            chno=str(item["chno"]),
            tvg_id=final_tvg_id,
            tvg_name=final_tvg_name,
            logo=final_logo,
            group=final_group,
            title=final_title,
            url=final_url,
        ))
        used_urls.add(final_url)

    if INCLUDE_EXTRA_IPTV_ORG:
        next_chno = 900
        for ext in external_entries:
            ext_url = ext.get("url", "")
            if not ext_url or ext_url in used_urls:
                continue
            title = ext.get("title") or ext.get("tvg_name") or "Canale Extra"
            tvg_name = ext.get("tvg_name") or title
            blocks.append(format_channel_block(
                chno=str(next_chno),
                tvg_id=ext.get("tvg_id", ""),
                tvg_name=tvg_name,
                logo=ext.get("logo", ""),
                group="Extra",
                title=title,
                url=ext_url,
            ))
            used_urls.add(ext_url)
            next_chno += 1

    output_text = "\n\n".join(blocks) + "\n"
    with open("playlist.m3u", "w", encoding="utf-8") as f:
        f.write(output_text)

    print(f"Generata playlist.m3u con {len(blocks) - 1} canali.")


if __name__ == "__main__":
    main()
