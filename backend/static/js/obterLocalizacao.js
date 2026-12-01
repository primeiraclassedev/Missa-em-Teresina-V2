document.addEventListener("DOMContentLoaded", function () {
    const deveExecutar = document.body.dataset.autoLocalizacao === "true";

    if (!deveExecutar) {
        return;
    }

    const url = new URL(window.location.href);
    const params = url.searchParams;

    const lat = Number(params.get("lat"));
    const lon = Number(params.get("lon"));
    const localizacao = params.get("localizacao");

    const latValida = Number.isFinite(lat) && lat >= -90 && lat <= 90;
    const lonValida = Number.isFinite(lon) && lon >= -180 && lon <= 180;

    const temCoordenadasValidas = latValida && lonValida;
    const jaTentouLocalizar =
        localizacao === "ok" ||
        localizacao === "negada" ||
        localizacao === "indisponivel" ||
        localizacao === "imprecisa";

    if (temCoordenadasValidas || jaTentouLocalizar) {
        return;
    }

    if (!navigator.geolocation) {
        params.set("localizacao", "indisponivel");
        window.location.replace(`${url.pathname}?${params.toString()}`);
        return;
    }

    navigator.geolocation.getCurrentPosition(
        function (position) {
            const { latitude, longitude, accuracy } = position.coords;

            params.set("lat", latitude.toFixed(7));
            params.set("lon", longitude.toFixed(7));
            params.set("accuracy", Math.round(accuracy));
            params.set("localizacao", "ok");

            window.location.replace(`${url.pathname}?${params.toString()}`);
        },
        function (error) {
            params.set("localizacao", "negada");

            if (error && error.code) {
                params.set("erro_geo", error.code);
            }

            window.location.replace(`${url.pathname}?${params.toString()}`);
        },
        {
            enableHighAccuracy: true,
            timeout: 15000,
            maximumAge: 0
        }
    );
});