import { Property } from 'db/models/Property';
import axios from 'axios';
import { head, isEmpty, isNil, size } from 'lodash';

export async function getRealtyMoleEstimatedSalePriceApi(property: Property) {
    const { data } = await axios.get('https://realty-mole-property-api.p.rapidapi.com/salePrice', {
        params: {
            compCount: '5',
            squareFootage: property.sqft,
            bathrooms: property.fullBaths,
            latitude: property.lat,
            longitude: property.long,
            bedrooms: property.bedrooms,
            propertyType: 'Single Family',
        },
        headers: {
            'x-rapidapi-host': 'realty-mole-property-api.p.rapidapi.com',
            'x-rapidapi-key': process.env.RAPIDAPI_KEY,
        },
    });
    return data;
}

async function getZillowPropertyId(property: Property) {
    const { data } = await axios.get('https://zillow-zestimate.p.rapidapi.com/search', {
        params: {
            query: [property.lineOne, property.lineTwo, property.city, property.state].filter((a) => a).join(', '),
        },

        headers: {
            'x-rapidapi-host': 'zillow-zestimate.p.rapidapi.com',
            'x-rapidapi-key': process.env.RAPIDAPI_KEY,
        },
    });
    const results = data.results || [];
    const zillowId = results.find(
        (result) => result.metaData.zipCode === property.zip && result.metaData.unitNumber === property.lineTwo
    )?.metaData?.zpid;
    if (zillowId) {
        return zillowId;
    } else {
        if (isNil(property.mlsId)) {
            return undefined;
        }
        return await getZillowPropertyIdByMlsNumber(property);
    }
}

async function getZillowPropertyIdByMlsNumber(property: Property) {
    const { data } = await axios.get('https://zillow-com1.p.rapidapi.com/propertyByMls', {
        params: { mls: property.mlsId },

        headers: {
            'x-rapidapi-host': 'zillow-com1.p.rapidapi.com',
            'x-rapidapi-key': process.env.RAPIDAPI_KEY,
        },
    });
    return data.zpid;
}

async function getZillowSimilarProperties(property: Property) {
    let zillowId;
    try {
        zillowId = await getZillowPropertyId(property);
        if (isNil(zillowId)) {
            return [];
        }
        console.log({ zillowId });
        const { data } = await axios.get('https://zillow-zestimate.p.rapidapi.com/get-property', {
            params: { zpid: zillowId },
            headers: {
                'x-rapidapi-host': 'zillow-zestimate.p.rapidapi.com',
                'x-rapidapi-key': process.env.RAPIDAPI_KEY,
            },
        });
        const ret = data.property.comps.filter((property) => property.homeType != 'LOT');
        if (isEmpty(ret)) {
            return (await getZillowSimilarSalesBackup(zillowId)) || [];
        }
        return ret;
    } catch (error) {
        console.log('getZillowSimilarProperties', error);
    }
}

async function getZillowSimilarSalesBackup(zillowId: string) {
    try {
        const { data } = await axios.get('https://zillow-com1.p.rapidapi.com/similarSales', {
            params: { zpid: zillowId },

            headers: {
                'x-rapidapi-host': 'zillow-com1.p.rapidapi.com',
                'x-rapidapi-key': process.env.RAPIDAPI_KEY,
            },
        });

        return data.filter((prop) => prop.homeType === 'SINGLE_FAMILY');
    } catch (error) {
        console.log('getZillowSimilarSalesBackup', error);
        return [];
    }
}

function getTopPricePerSquareFoot(compProperties: any[]) {
    const pricePerSquareFoot: number[] = [];
    compProperties
        .filter((property) => property.livingArea > 0)
        .map((compProperty) => {
            pricePerSquareFoot.push(compProperty.price / (compProperty?.livingArea || compProperty?.livingAreaValue));
        });

    pricePerSquareFoot.sort((a, b) => b - a);
    if (size(pricePerSquareFoot) > 10) {
        return pricePerSquareFoot[0];
    } else if (size(pricePerSquareFoot) >= 5) {
        return (pricePerSquareFoot[0] + pricePerSquareFoot[1]) / 2;
    } else if (size(pricePerSquareFoot)) {
        return head(pricePerSquareFoot);
    } else {
        return;
    }
}

export async function getSalePriceApiResponse(property: Property) {
    console.log(
        'starting',
        [property.lineOne, property.lineTwo, property.city, property.state].filter((a) => a).join(', ')
    );
    const similarProperties = await getZillowSimilarProperties(property);
    const pricePerSquareFoot = await getTopPricePerSquareFoot(similarProperties);
    const postRemodelPrice = pricePerSquareFoot > 0 ? pricePerSquareFoot * property.sqft : undefined;
    console.log({
        postRemodelPrice,
        similarProperties: size(similarProperties),
        id: property.id,
        currPrice: property.price,
    });
    return { postRemodelPrice, similarProperties };
}
