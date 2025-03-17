const axios = require('axios');

// Configuration
const projectId = "6";
const apiKeyName = "a2fd3ce";
const secret = "";
const clientApiKey = "";

// Coinbase API endpoint
const API_URL = "https://api.coinbase.com/v2/prices";

// Function to fetch market price
const getMarketPrice = async (cryptoPair = "BTC-USD") => {
    try {
        const response = await axios.get(`${API_URL}/${cryptoPair}/spot`, {
            headers: {
                'CB-Project-Id': projectId,
                'CB-Api-Key-Name': apiKeyName,
                'CB-Secret': secret,
                'CB-Client-Api-Key': clientApiKey
            }
        });

        const priceData = response.data.data;
        console.log(`The current market price for ${cryptoPair} is: ${priceData.amount} ${cryptoPair.split('-')[1]}`);
    } catch (error) {
        console.error("Error fetching market price:", error.response?.data || error.message);
    }
};

// Call the function
getMarketPrice();
