import AWS from 'aws-sdk';
import { head, omit, size } from 'lodash';
import { envConfig } from 'util/environment';

export const rekognitionSingleton = new AWS.Rekognition({
    region: envConfig.AWS_REGION,
    accessKeyId: envConfig.AWS_ACCESS_KEY_ID,
    secretAccessKey: envConfig.AWS_SECRET_ACCESS_KEY,
});

// NOTE IF YOU CHANGE THIS MESSAGE PIETRO
const getBaseLabel = (name: string) => {
    const wordsToStrip = ['neutral', 'ugly', 'new', 'nice', 'old', 'dark', 'destroyed'];
    let cleanedName = name;
    wordsToStrip.map((word) => (cleanedName = cleanedName.replace(word, '')));
    if (!cleanedName.includes('light-fix')) {
        cleanedName = cleanedName.replace('light', '');
    }
    return cleanedName.replace('--', '');
};

// NOTE IF YOU CHANGE THIS MESSAGE PIETRO
const getSentiment = (label: string, confidence: number) => {
    const negativeIdentifers = ['old', 'ugly', 'destroyed'];
    const positiveIdentifers = ['nice', 'neutral', 'new'];

    for (let i = 0; i < size(negativeIdentifers); ++i) {
        if (label.includes(negativeIdentifers[i])) {
            return -1 * confidence;
        }
    }

    for (let i = 0; i < size(positiveIdentifers); ++i) {
        if (label.includes(positiveIdentifers[i])) {
            return 1 * confidence;
        }
    }

    return 0;
};

export const detectCustomLabelsForImages = async (bucket: string, images: string[]) => {
    const allLabels = [],
        aggregatedLabels = {},
        allSentiment = [];
    for (let i = 0; i < size(images); ++i) {
        const image = images[i];
        const room = await detectRoom(bucket, image);
        if (!room) {
            continue;
        }
        let sentiment = [];
        if (Object.keys(aggregatedLabels).includes(room)) {
            sentiment = aggregatedLabels[room];
        }
        const labels = await detectCustomLabels(bucket, image, room);
        for (let j = 0; j < size(labels); j++) {
            const label = labels[j];
            const strippedName = label.Name.replace(room, '');
            let baseLabel = getBaseLabel(label.Name);
            if (baseLabel.startsWith('-')) {
                baseLabel = baseLabel.substring(1);
            }
            if (baseLabel.endsWith('-')) {
                baseLabel = baseLabel.slice(0, -1);
            }
            if (!sentiment.includes(baseLabel)) {
                sentiment[baseLabel] = { num: 0, value: 0 };
            }
            const sent = getSentiment(strippedName, label.Confidence);
            const currSent = sentiment[baseLabel];
            currSent.value = currSent.value + sent;
            currSent.num = currSent.num + 1;
        }
        aggregatedLabels[room] = sentiment;
        allSentiment.push(sentiment);
        allLabels.push(labels);
    }
    return { aggregatedLabels, allLabels, allSentiment };
};

export const detectCustomLabels = async (bucket: string, name: string, room: string) => {
    let ProjectVersionArn;
    if (room === 'kitchen') {
        ProjectVersionArn =
            'arn:aws:rekognition:us-east-1:000000000000:project/kitchen-labeling/version/kitchen-labeling.2022-02-11T14.16.28/1644617789083';
    } else if (room === 'exterior' || room == 'general') {
        ProjectVersionArn =
            'arn:aws:rekognition:us-east-1:000000000000:project/propertybot-v3-rehab-rekognition/version/propertybot-v3-rehab-rekognition.2021-09-07T12.03.54/1631041434161';
    } else if (room === 'bathroom') {
        ProjectVersionArn =
            'arn:aws:rekognition:us-east-1:000000000000:project/bathroom-labels-full/version/bathroom-labels-full.2022-04-24T12.50.23/1650829823371';
    }
    var params = {
        Image: {
            S3Object: {
                Bucket: bucket,
                Name: name,
            },
        },
        ProjectVersionArn,
        MaxResults: 100,
        MinConfidence: 30,
    };
    const { CustomLabels } = await rekognitionSingleton.detectCustomLabels(params).promise();

    return CustomLabels.map((label) => omit(label, 'Geometry'));
};

export const detectRoom = async (bucket: string, name: string) => {
    var params = {
        Image: {
            S3Object: {
                Bucket: bucket,
                Name: name,
            },
        },
    };
    const mappedGeneralLabels = {
        Indoors: 'general',
        Bedroom: 'general',
        'Dining Room': 'general',
        'Living Room': 'general',
        Outdoors: 'exterior',
        Room: 'general',
    };
    const mappedSpecificLabels = {
        Bathroom: 'bathroom',
        Kitchen: 'kitchen',
    };

    const { Labels } = await rekognitionSingleton.detectLabels(params).promise();
    const sortedLabels = Labels.sort((a, b) => b.Confidence - a.Confidence);
    const matchedSpecificLabel = sortedLabels.find((label) => mappedSpecificLabels[label.Name]);
    const matchedGeneralLabel = sortedLabels.find((label) => mappedGeneralLabels[label.Name]);
    const matchedLabel =
        mappedSpecificLabels[matchedSpecificLabel?.Name] || mappedGeneralLabels[matchedGeneralLabel?.Name];
    return matchedLabel;
};
