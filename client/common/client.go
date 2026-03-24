package common

import (
	"net"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/op/go-logging"
)

var log = logging.MustGetLogger("log")

// ClientConfig Configuration used by the client
type ClientConfig struct {
	ID             string
	ServerAddress  string
	LoopAmount     int
	LoopPeriod     time.Duration
	BatchMaxAmount int
}

// Client Entity that encapsulates how
type Client struct {
	config            ClientConfig
	conn              net.Conn
	shutdownRequested bool
}

// NewClient Initializes a new client receiving the configuration
// as a parameter
func NewClient(config ClientConfig) *Client {
	client := &Client{
		config: config,
	}
	return client
}

func (c *Client) betsFilePath() string {
	return "/data/agency-" + c.config.ID + ".csv"
}

func (c *Client) Shutdown() {
	c.shutdownRequested = true
	if c.conn != nil {
		c.conn.Close()
	}
}

func (c *Client) createClientSocket() error {
	conn, err := net.Dial("tcp", c.config.ServerAddress)
	if err != nil {
		log.Criticalf(
			"action: connect | result: fail | client_id: %v | error: %v",
			c.config.ID,
			err,
		)
		return err
	}
	c.conn = conn
	return nil
}

// StartClientLoop ahora envía batches leídos desde CSV.
func (c *Client) StartClientLoop() {
	sigChan := make(chan os.Signal, 1)
	signal.Notify(sigChan, syscall.SIGTERM)
	defer signal.Stop(sigChan)

	go func() {
		<-sigChan
		log.Infof("action: shutdown_requested | result: success | client_id: %v", c.config.ID)
		c.Shutdown()
	}()

	if c.config.BatchMaxAmount <= 0 {
		log.Errorf("action: read_config | result: fail | client_id: %v | error: batch.maxAmount inválido", c.config.ID)
		return
	}

	betsFilePath := c.betsFilePath()

	apuestas, err := LeerApuestasDesdeCSV(betsFilePath, c.config.ID)
	if err != nil {
		log.Errorf(
			"action: read_csv | result: fail | client_id: %v | file: %v | error: %v",
			c.config.ID,
			betsFilePath,
			err,
		)
		return
	}

	batches := partirEnBatches(apuestas, c.config.BatchMaxAmount)

	for batchID, batch := range batches {
		if c.shutdownRequested {
			log.Infof("action: loop_finished | result: success | client_id: %v", c.config.ID)
			return
		}

		err := c.createClientSocket()
		if err != nil {
			return
		}

		err = c.conn.SetDeadline(time.Now().Add(3 * time.Second))
		if err != nil {
			log.Errorf(
				"action: socket_deadline | result: fail | client_id: %v | error: %v",
				c.config.ID,
				err,
			)
			c.conn.Close()
			c.conn = nil
			return
		}

		payload, err := SerializarBatch(batch)
		if err != nil {
			log.Errorf(
				"action: serializar_batch | result: fail | client_id: %v | error: %v",
				c.config.ID,
				err,
			)
			c.conn.Close()
			c.conn = nil
			return
		}

		err = enviarMensaje(c.conn, payload)
		if err != nil {
			log.Errorf(
				"action: send_message | result: fail | client_id: %v | batch_id: %v | error: %v",
				c.config.ID,
				batchID+1,
				err,
			)
			c.conn.Close()
			c.conn = nil
			return
		}

		msg, err := recibirMensaje(c.conn)
		c.conn.Close()
		c.conn = nil

		if err != nil {
			log.Errorf(
				"action: receive_message | result: fail | client_id: %v | batch_id: %v | error: %v",
				c.config.ID,
				batchID+1,
				err,
			)
			return
		}

		log.Infof(
			"action: receive_message | result: success | client_id: %v | msg: %v | cantidad: %v",
			c.config.ID,
			msg,
			len(batch),
		)

		if msg != "OK" {
			log.Errorf(
				"action: batch_enviado | result: fail | client_id: %v | batch_id: %v | cantidad: %v",
				c.config.ID,
				batchID+1,
				len(batch),
			)
			return
		}

		log.Infof(
			"action: batch_enviado | result: success | client_id: %v | batch_id: %v | cantidad: %v",
			c.config.ID,
			batchID+1,
			len(batch),
		)

		time.Sleep(c.config.LoopPeriod)
	}

	log.Infof("action: loop_finished | result: success | client_id: %v", c.config.ID)
}

func partirEnBatches(apuestas []Apuesta, maxAmount int) [][]Apuesta {
	if len(apuestas) == 0 {
		return [][]Apuesta{}
	}

	var batches [][]Apuesta
	for i := 0; i < len(apuestas); i += maxAmount {
		fin := i + maxAmount
		if fin > len(apuestas) {
			fin = len(apuestas)
		}
		batches = append(batches, apuestas[i:fin])
	}
	return batches
}