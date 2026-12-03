const https = require("https");

https
  .get("https://ipwho.is/", (response) => {
    let body = "";

    response.on("data", (chunk) => {
      body += chunk;
    });

    response.on("end", () => {
      try {
        const location = JSON.parse(body);

        if (!location.success) {
          throw new Error(location.message || "Location lookup failed");
        }

        console.log(
          JSON.stringify({
            city: location.city,
            region: location.region,
            country: location.country,
            latitude: location.latitude,
            longitude: location.longitude,
          }),
        );
      } catch (error) {
        console.error(error.message);
        process.exit(1);
      }
    });
  })
  .on("error", (error) => {
    console.error(error.message);
    process.exit(1);
  });
