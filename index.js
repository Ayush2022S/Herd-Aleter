const express = require('express');
const { Kafka } = require('kafkajs');
const cors = require('cors');

const app = express();
app.use(express.json());
app.use(cors()); // Enable CORS for all routes

const kafka = new Kafka({ brokers: ['localhost:9092'] });
const producer = kafka.producer();
const topic = 'user_events';

app.post('/track', async (req, res) => {
  try {
    const event = req.body;
    console.log('Received event:', event);

    await producer.send({
      topic: topic,
      messages: [{ 
        key: event.product_id, 
        value: JSON.stringify(event) 
      }],
    });
    res.status(204).send();
  } catch (error) {
    console.error('Error processing event:', error);
    res.status(500).send('Error processing event');
  }
});

async function start() {
  await producer.connect();
  app.listen(3000, () => console.log('Collector listening on http://localhost:3000'));
}

start();