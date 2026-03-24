package common

import (
	"bufio"
	"fmt"
	"net"
	"time"
	"os"
	"os/signal"
	"syscall"

	"github.com/op/go-logging"
)


var log = logging.MustGetLogger("log")

// ClientConfig Configuration used by the client
type ClientConfig struct {
	ID            string
	ServerAddress string
	LoopAmount    int
	LoopPeriod    time.Duration
}

// Client Entity that encapsulates how
type Client struct {
	config ClientConfig
	conn   net.Conn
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

func (c *Client) Shutdown() {
	c.shutdownRequested = true
	if c.conn != nil {
		c.conn.Close()
	}
}

// CreateClientSocket Initializes client socket. In case of
// failure, error is printed in stdout/stderr and exit 1
// is returned
func (c *Client) createClientSocket() error {
	conn, err := net.Dial("tcp", c.config.ServerAddress)
	if err != nil {
		log.Criticalf(
			"action: connect | result: fail | client_id: %v | error: %v",
			c.config.ID,
			err,
		)
	}
	c.conn = conn
	return nil
}

// StartClientLoop Send messages to the client until some time threshold is met
func (c *Client) StartClientLoop() {
	sigChan := make(chan os.Signal, 1)
	signal.Notify(sigChan, syscall.SIGTERM)

	go func() {
		<-sigChan
		log.Infof("action: shutdown_requested | result: success | client_id: %v", c.config.ID)
		c.Shutdown()
	}()

	// Messages if the message amount threshold has not been surpassed
	for msgID := 1; msgID <= c.config.LoopAmount; msgID++ {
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
			return
		}

		apuesta := ConstruirApuestaDesdeEntorno(c.config.ID)

		apuestaSerializada, err := SerializarApuesta(apuesta)
		if err != nil {
			log.Errorf(
				"action: serializar_apuesta | result: fail | client_id: %v | error: %v",
				c.config.ID,
				err,
			)
			c.conn.Close()
			return
		}

		err = enviarMensaje(c.conn, apuestaSerializada)
		if err != nil {
			log.Errorf(
				"action: send_message | result: fail | client_id: %v | error: %v",
				c.config.ID,
				err,
			)
			c.conn.Close()
			return
		}

		msg, err := recibirMensaje(c.conn)
		c.conn.Close()

		if err != nil {
			log.Errorf(
				"action: receive_message | result: fail | client_id: %v | error: %v",
				c.config.ID,
				err,
			)
			return
		}

		log.Infof(
			"action: receive_message | result: success | client_id: %v | msg: %v",
			c.config.ID,
			msg,
		)

		log.Infof(
			"action: apuesta_enviada | result: success | dni: %v | numero: %v",
			apuesta.Documento,
			apuesta.Numero,
		)

		// Wait a time between sending one message and the next one
		time.Sleep(c.config.LoopPeriod)
	}

	log.Infof("action: loop_finished | result: success | client_id: %v", c.config.ID)
}